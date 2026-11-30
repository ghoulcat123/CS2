"""Small versioned contracts; no source access or predictive capability is implied."""

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Protocol

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

Nonempty = Annotated[str, Field(min_length=1)]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Sport(StrEnum):
    CS2 = "cs2"
    TABLE_TENNIS = "table_tennis"


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Identity(Contract):
    sport: Sport
    provider: Nonempty
    source_id: Nonempty
    canonical_id: Nonempty | None = None


class Provenance(Contract):
    provider: Nonempty
    source_event_id: Nonempty
    source_reference: Nonempty
    occurred_at: AwareDatetime
    available_at: AwareDatetime | None = None
    retrieved_at: AwareDatetime
    sha256: Digest

    @model_validator(mode="after")
    def chronology(self):
        if self.occurred_at > self.retrieved_at:
            raise ValueError("Historical record cannot occur after retrieval")
        if self.available_at is not None and not (
            self.occurred_at <= self.available_at <= self.retrieved_at
        ):
            raise ValueError("Invalid historical result availability")
        return self


class PermissionRecord(Contract):
    """Owner-reviewed evidence, not a license inferred from public visibility."""

    permission_id: Nonempty
    provider: Nonempty
    evidence_reference: Nonempty
    evidence_sha256: Digest
    reviewed_by: Nonempty
    reviewed_at: AwareDatetime
    expires_at: AwareDatetime | None = None
    allowed_uses: frozenset[str]

    def require(self, now: datetime, *uses: str) -> None:
        if self.reviewed_at > now or (self.expires_at and self.expires_at <= now):
            raise ValueError("Permission review is future-dated or expired")
        if not set(uses).issubset(self.allowed_uses):
            raise ValueError("Permission does not cover required uses")


class HistoricalRecord(Contract):
    sport: Sport
    provenance: Provenance
    processing_version: Nonempty
    permission_id: Nonempty


class FeatureSnapshot(Contract):
    sport: Sport
    event: Identity
    cutoff: AwareDatetime
    latest_input_available_at: AwareDatetime
    dataset_sha256: Digest
    feature_version: Nonempty

    @model_validator(mode="after")
    def no_future_inputs(self):
        if self.latest_input_available_at >= self.cutoff:
            raise ValueError("Inputs must be available strictly before the prediction cutoff")
        if self.event.sport != self.sport:
            raise ValueError("Sport identity mismatch")
        return self


class PropDefinition(Contract):
    sport: Sport
    metric: Nonempty
    scope: Nonempty
    definition_version: Nonempty
    settlement_reference: Nonempty | None = None


class ForecastMetadata(Contract):
    sport: Sport
    model_version: Nonempty
    generated_at: AwareDatetime
    feature_cutoff: AwareDatetime
    calibration_version: Nonempty | None = None
    uncertainty_method: Nonempty
    source_freshness_at: AwareDatetime


class DataSourceAdapter(Protocol):
    sport: Sport

    def inspect(self, source: str) -> HistoricalRecord: ...


class PredictiveDistribution(Protocol):
    metadata: ForecastMetadata

    def threshold_probabilities(self, threshold: float) -> tuple[float, float, float]:
        """Return P(less), P(equal), P(more); no independence assumption."""
        ...


class OutcomeReconciler(Protocol):
    def reconcile(self, parsed: HistoricalRecord, official: HistoricalRecord) -> list[str]:
        """Return mismatches; both records must retain independent provenance."""
        ...

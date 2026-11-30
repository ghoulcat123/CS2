# Phase 2 — free-first authorized CS2 and table-tennis acquisition

**2026-11-14 controlling implementation update:**
[automatic-feed-implementation-report.md](automatic-feed-implementation-report.md)
and [security-audit-report.md](security-audit-report.md). Disabled Cito/shared
collection infrastructure and additive `0002_collection` are implemented/tested.
119 tests pass. Stage 7 requires approval before the first new real provider pilot;
no six-hour real operation is claimed. [Operations](collection-operations.md).
GRID is preserved with transport hardening; the older “unchanged” statements below
describe the prior milestone. Free-first TT research and Sportradar are preserved.

**2026-11-13 controlling amendment:** [free-first-source-review.md](free-first-source-review.md)
and [free-samples-operations.md](free-samples-operations.md) supersede the acquisition
priority and zero-retrieval status below. The older GRID pilot description is retained
as historical context. Free permitted samples for both sports have now been retrieved;
none is production-qualified or training-ready. The GRID adapter remains unchanged.

## Updated execution order

1. Free-first evaluation for both sports in this same application: completed bounded
   EsportsOdds historical CS2 and CC BY table-tennis sample retrievals. Keep raw data
   quarantined with permissions, hashes, retrieval times and actual field inventories.
2. Resolve source authenticity, identity mapping, scoring completeness, retention and
   ML rights before selecting a production feed. No unauthorized scraping or inferred
   rights from public page access. Evaluate free account options before paid ones.
3. After source acceptance, generalize existing GRID-specific capture/health helpers
   through additive migrations, preserving database constraints and immutable records.
   Add modular adapters with cursor checkpoints, bounded backfills, correction sweeps,
   unfinished-event watchlists, quota-aware retries, incremental refresh and freshness
   monitoring. Fixed sandboxes must never be scheduled as current-data feeds.
4. Build reproducible manifests with raw/evidence hashes, parser versions, identity
   mappings, lifecycle and first-observed time. Never backdate a backfill. Pre-match
   features must precede cutoff; post-match labels are separate. TT date-only records
   cannot establish same-day order or publication time; supplied Elo is not trusted.
5. Continue CS2 normalization/features and qualified CS2 models, then TT scoring and
   its independent models. Establish sufficient representative history and a locked
   temporal evaluation protocol before training. Counts alone are not readiness.
6. Verified changes enqueue prediction refreshes only for qualified sport models;
   append new forecasts without rewriting old ones. Existing refreshes remain blocked.
   Shared optimizer/backend completion follows; full GUI last, then final hardening.

GRID remains prepared for future individual research/trial access if offered; verify
scope, expiry, historical retention, ML and intended prediction use before entering a
key. No free individual entitlement is assumed. Sportradar remains the future licensed
TT candidate, subject to exact league/scoring coverage and retention/training rights.
Demo parsing stays optional independent CS2 verification/enrichment.

No production DB changes, purchases, accounts, cloud resources, installations, model
training or GUI work occurred in this amendment. Original backend work/tests remain.

## Previous automatic-feed pilot (superseded priority/status)

The owner has selected automatic authorized APIs/data feeds as the primary method.
GRID Central Data / Series State is first; FACEIT and PandaScore are additional
candidates. Sportradar is the table-tennis candidate in its own later model phase.

The controlling implementation plan and field evidence table are in
[automatic-feeds-plan.md](automatic-feeds-plan.md). Setup, bounded backfill, checkpoint
resume, scheduled incremental polling and the prepared provider access inquiry are
in [grid-operations.md](grid-operations.md).

Current implementation: disabled GRID OA adapter, additive PostgreSQL feed migration,
append-only revisions, rate/retry/pagination handling, as-of snapshots, blocked refresh
requests and authenticated freshness monitoring. Current real-data result: zero
records retrieved, no fields verified, no training-ready dataset. Provider access and
reviewed permissions are required before the first genuine API proof of concept.

Demo parsing is optional independent verification/enrichment, not the primary intake
or a prerequisite for feed access. Its earlier implementation details are retained in
[demo-verification-reference.md](demo-verification-reference.md); acquisition priorities
in that archived reference are superseded by this plan.

Preserve the foundation, original tests, separate sport models and backend-first
sequence. Build the GUI only after real-data and model/backend acceptance gates pass.

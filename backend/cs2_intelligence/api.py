import secrets
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from starlette.middleware.trustedhost import TrustedHostMiddleware

from cs2_intelligence.api_security import LocalBoundary
from cs2_intelligence.providers.coordinator import diagnostics
from cs2_intelligence.providers.storage import source_health
from cs2_intelligence.settings import Settings
from cs2_intelligence.sports.contracts import Sport


class Health(BaseModel):
    status: Literal["ok"] = "ok"
    scope: Literal["process_only"] = "process_only"


class OwnerDefaults(BaseModel):
    entry_size: int = Field(default=3, ge=2)
    requested_leg_range: list[int] = Field(default_factory=lambda: list(range(2, 7)))
    sport_filters: list[Sport] = Field(default_factory=lambda: list(Sport))
    optimization: str = "balanced"
    risk_preference: int = Field(default=35, ge=0, le=100)
    categories: str = "all_eligible"
    mix_and_match: bool = True
    per_leg_customization: bool = True
    paper_mode: bool = True
    real_money_submission: bool = False
    eligible_leg_counts: list[int] = Field(default_factory=list)
    eligibility_status: str = "unverified_contest_rules"


class SystemStatus(BaseModel):
    phase: str = "foundation"
    data_sources: str = "not_configured"
    qualified_models: int = 0
    predictions_available: bool = False
    contest_rules: str = "unverified"
    sport_status: dict[Sport, str] = Field(
        default_factory=lambda: {
            Sport.CS2: "awaiting_authorized_feed_access",
            Sport.TABLE_TENNIS: "research_only_no_data_or_models",
        }
    )


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()
    engine = create_engine(
        config.database_url.get_secret_value(),
        pool_pre_ping=True,
        connect_args={"connect_timeout": 3, "options": "-c statement_timeout=5000"},
        pool_size=4,
        max_overflow=0,
        pool_timeout=3,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        engine.dispose()

    app = FastAPI(
        title="CS2 Intelligence",
        version="0.1.0",
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    bearer = HTTPBearer(auto_error=False)
    app.add_middleware(LocalBoundary)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]"])

    def authenticate(
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    ) -> None:
        if credentials is None or not secrets.compare_digest(
            credentials.credentials.encode(), config.api_token.get_secret_value().encode()
        ):
            raise HTTPException(401, "Unauthorized", headers={"WWW-Authenticate": "Bearer"})

    protected = [Depends(authenticate)]

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"message": exc.detail}},
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        # Do not echo user input, credentials, or connection strings.
        return JSONResponse(status_code=422, content={"error": {"message": "Invalid request"}})

    @app.get("/health/live", response_model=Health)
    def liveness():
        return Health()

    @app.get("/health/ready", dependencies=protected)
    def readiness():
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
        except SQLAlchemyError:
            return JSONResponse(
                status_code=503,
                content={"error": {"message": "Database unavailable"}},
            )
        return {"status": "ok", "scope": "database_connectivity_only"}

    @app.get("/v1/system", response_model=SystemStatus, dependencies=protected)
    def status():
        return SystemStatus()

    @app.get("/v1/data-sources", dependencies=protected)
    def data_sources():
        try:
            with engine.connect() as connection:
                return {
                    "sources": [source_health(connection, stale_seconds=config.stale_seconds)],
                    "collection": diagnostics(connection, stale_seconds=config.stale_seconds),
                    "default_refresh_seconds": config.refresh_seconds,
                }
        except SQLAlchemyError:
            return JSONResponse(
                status_code=503,
                content={
                    "error": {
                        "message": "Source status unavailable; database or migration required"
                    }
                },
            )

    @app.get("/v1/settings/defaults", response_model=OwnerDefaults, dependencies=protected)
    def defaults():
        return OwnerDefaults()

    @app.get("/openapi.json", dependencies=protected, include_in_schema=False)
    def schema():
        return app.openapi()

    return app

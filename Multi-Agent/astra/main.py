"""FastAPI router for ASTRA."""

import logging

from fastapi import APIRouter, Depends
from fastapi import HTTPException

from agents.astra.config import AstraSettings, get_settings
from agents.astra.schema import AgentOutput, AstraRequest
from agents.astra.parser import AstraParseError
from agents.astra.service import AstraProviderError, AstraService, build_analyzer
from agents.astra.utils import elapsed_timer, new_request_id
from agents.astra.validator import AstraValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/astra", tags=["ASTRA"])


def get_astra_service(settings: AstraSettings = Depends(get_settings)) -> AstraService:
    """FastAPI dependency that builds the ASTRA service."""

    return AstraService(analyzer=build_analyzer(settings), settings=settings)


def to_http_error(exc: Exception) -> HTTPException:
    """Map domain exceptions to FastAPI HTTP errors."""

    if isinstance(exc, AstraValidationError):
        return HTTPException(status_code=422, detail=str(exc))
    if isinstance(exc, (AstraParseError, AstraProviderError)):
        return HTTPException(status_code=502, detail=str(exc))
    return HTTPException(status_code=500, detail="ASTRA failed to process the request.")


@router.post("/run", response_model=AgentOutput)
def run_astra(request: AstraRequest, service: AstraService = Depends(get_astra_service)) -> AgentOutput:
    """Run ASTRA against a project idea and return strict JSON."""

    request_id = new_request_id()
    with elapsed_timer() as timer:
        try:
            output, usage = service.run(request, request_id)
        except Exception as exc:
            logger.exception("ASTRA failed", extra={"request_id": request_id})
            raise to_http_error(exc) from exc

    logger.info(
        "ASTRA completed",
        extra={
            "request_id": request_id,
            "execution_time_ms": timer.elapsed_ms,
            "prompt_tokens": usage.prompt_tokens,
            "completion_tokens": usage.completion_tokens,
        },
    )
    return output

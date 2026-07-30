"""FastAPI router for GapFinder Agent."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.astra.utils import elapsed_timer, new_request_id
from agents.gapfinder.config import GapFinderSettings, get_settings
from agents.gapfinder.schema import GapFinderOutput, GapFinderRequest
from agents.gapfinder.service import GapFinderService, GapFinderServiceError, build_gapfinder_service
from agents.gapfinder.validator import GapFinderValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/gapfinder", tags=["GapFinder"])


def get_gapfinder_service(settings: GapFinderSettings = Depends(get_settings)) -> GapFinderService:
    """FastAPI dependency for GapFinder service."""

    return build_gapfinder_service(settings)


@router.post("/run", response_model=GapFinderOutput)
def run_gapfinder(request: GapFinderRequest, service: GapFinderService = Depends(get_gapfinder_service)) -> GapFinderOutput:
    """Run GapFinder from ASTRA and Discovery structured outputs."""

    request_id = new_request_id().replace("astra-", "gapfinder-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request, request_id)
        except GapFinderValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (GapFinderServiceError, FileNotFoundError) as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("GapFinder failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="GapFinder failed to process the Discovery output.") from exc

    logger.info("GapFinder completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output

"""FastAPI router for ReportForge."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.astra.utils import elapsed_timer, new_request_id
from agents.reportforge.config import ReportForgeSettings, get_settings
from agents.reportforge.schema import ReportForgeOutput, ReportForgeRequest
from agents.reportforge.service import ReportForgeService, ReportForgeServiceError, build_reportforge_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/reportforge", tags=["ReportForge"])


def get_reportforge_service(settings: ReportForgeSettings = Depends(get_settings)) -> ReportForgeService:
    """FastAPI dependency for ReportForge service."""

    return build_reportforge_service(settings)


@router.post("/run", response_model=ReportForgeOutput)
def run_reportforge(request: ReportForgeRequest, service: ReportForgeService = Depends(get_reportforge_service)) -> ReportForgeOutput:
    """Run ReportForge from previous-agent structured outputs."""

    request_id = new_request_id().replace("astra-", "reportforge-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request, request_id)
        except ReportForgeServiceError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("ReportForge failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="ReportForge failed to generate the innovation audit.") from exc

    logger.info("ReportForge completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output


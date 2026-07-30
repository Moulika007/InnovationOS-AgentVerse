"""FastAPI router for Evolution Agent."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.astra.utils import elapsed_timer, new_request_id
from agents.evolution.config import EvolutionSettings, get_settings
from agents.evolution.schema import EvolutionOutput, EvolutionRequest
from agents.evolution.service import EvolutionService, EvolutionServiceError, build_evolution_service
from agents.evolution.validator import EvolutionValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/evolution", tags=["Evolution"])


def get_evolution_service(settings: EvolutionSettings = Depends(get_settings)) -> EvolutionService:
    """FastAPI dependency for Evolution service."""

    return build_evolution_service(settings)


@router.post("/run", response_model=EvolutionOutput)
def run_evolution(request: EvolutionRequest, service: EvolutionService = Depends(get_evolution_service)) -> EvolutionOutput:
    """Run Evolution from ASTRA, Discovery, and GapFinder structured outputs."""

    request_id = new_request_id().replace("astra-", "evolution-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request, request_id)
        except EvolutionValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (EvolutionServiceError, FileNotFoundError) as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Evolution failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="Evolution failed to process previous-agent outputs.") from exc

    logger.info("Evolution completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output

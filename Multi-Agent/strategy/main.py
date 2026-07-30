"""FastAPI router for Strategy Agent."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.astra.utils import elapsed_timer, new_request_id
from agents.strategy.config import StrategySettings, get_settings
from agents.strategy.schema import StrategyOutput, StrategyRequest
from agents.strategy.service import StrategyService, StrategyServiceError, build_strategy_service
from agents.strategy.validator import StrategyValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/strategy", tags=["Strategy"])


def get_strategy_service(settings: StrategySettings = Depends(get_settings)) -> StrategyService:
    """FastAPI dependency for Strategy service."""

    return build_strategy_service(settings)


@router.post("/run", response_model=StrategyOutput)
def run_strategy(request: StrategyRequest, service: StrategyService = Depends(get_strategy_service)) -> StrategyOutput:
    """Run Strategy from previous-agent structured outputs."""

    request_id = new_request_id().replace("astra-", "strategy-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request, request_id)
        except StrategyValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (StrategyServiceError, FileNotFoundError) as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Strategy failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="Strategy failed to process previous-agent outputs.") from exc

    logger.info("Strategy completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output


"""FastAPI router for Critic Agent."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.astra.utils import elapsed_timer, new_request_id
from agents.critic.config import CriticSettings, get_settings
from agents.critic.schema import CriticOutput, CriticRequest
from agents.critic.service import CriticService, CriticServiceError, build_critic_service
from agents.critic.validator import CriticValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/critic", tags=["Critic"])


def get_critic_service(settings: CriticSettings = Depends(get_settings)) -> CriticService:
    """FastAPI dependency for Critic service."""

    return build_critic_service(settings)


@router.post("/run", response_model=CriticOutput)
def run_critic(request: CriticRequest, service: CriticService = Depends(get_critic_service)) -> CriticOutput:
    """Run Critic from previous-agent structured outputs."""

    request_id = new_request_id().replace("astra-", "critic-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request, request_id)
        except CriticValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (CriticServiceError, FileNotFoundError) as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Critic failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="Critic failed to process previous-agent outputs.") from exc

    logger.info("Critic completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output

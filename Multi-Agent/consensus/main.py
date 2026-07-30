"""FastAPI router for Consensus & Innovation Advisor."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.astra.utils import elapsed_timer, new_request_id
from agents.consensus.config import ConsensusSettings, get_settings
from agents.consensus.schema import ConsensusOutput, ConsensusRequest
from agents.consensus.service import ConsensusService, ConsensusServiceError, build_consensus_service
from agents.consensus.validator import ConsensusValidationError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/consensus", tags=["Consensus"])


def get_consensus_service(settings: ConsensusSettings = Depends(get_settings)) -> ConsensusService:
    """FastAPI dependency for Consensus service."""

    return build_consensus_service(settings)


@router.post("/run", response_model=ConsensusOutput)
def run_consensus(request: ConsensusRequest, service: ConsensusService = Depends(get_consensus_service)) -> ConsensusOutput:
    """Run Consensus from previous-agent structured outputs."""

    request_id = new_request_id().replace("astra-", "consensus-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request, request_id)
        except ConsensusValidationError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except (ConsensusServiceError, FileNotFoundError) as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Consensus failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="Consensus failed to process previous-agent outputs.") from exc

    logger.info("Consensus completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output


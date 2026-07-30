"""FastAPI router for Discovery Agent."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from agents.discovery.config import DiscoverySettings, get_settings
from agents.discovery.schema import DiscoveryOutput, DiscoveryRequest
from agents.discovery.service import DiscoveryService, DiscoveryServiceError, build_discovery_service
from agents.discovery.services.embedding_service import EmbeddingServiceError
from agents.astra.utils import elapsed_timer, new_request_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agents/discovery", tags=["Discovery"])


def get_discovery_service(settings: DiscoverySettings = Depends(get_settings)) -> DiscoveryService:
    """FastAPI dependency for Discovery service."""

    return build_discovery_service(settings)


@router.post("/run", response_model=DiscoveryOutput)
def run_discovery(request: DiscoveryRequest, service: DiscoveryService = Depends(get_discovery_service)) -> DiscoveryOutput:
    """Run Discovery from ASTRA structured output."""

    request_id = new_request_id().replace("astra-", "discovery-")
    with elapsed_timer() as timer:
        try:
            output = service.run(request.astra_output, request_id)
        except EmbeddingServiceError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except DiscoveryServiceError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Discovery failed", extra={"request_id": request_id})
            raise HTTPException(status_code=500, detail="Discovery failed to process the ASTRA output.") from exc

    logger.info("Discovery completed", extra={"request_id": request_id, "execution_time_ms": timer.elapsed_ms})
    return output


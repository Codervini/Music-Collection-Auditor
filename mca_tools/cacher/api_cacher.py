from datetime import timedelta
from pathlib import Path

from requests_cache import CachedSession

from mca.core.logger import set_logger

logger = set_logger(__name__)
services = {"musicbrainz", "lastfm", "discogs", "spotify","restcountries"}

CACHE_DIR = Path(".cache/api")

def get_session(service: str, expiry_in_days: int = 69) -> CachedSession:
    if service not in services:
        logger.error("Invalid service selected")
        raise ValueError(f"Invalid service: {service}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    session =  CachedSession(
                    backend="sqlite",
                    cache_name=str(CACHE_DIR / service),
                    expire_after=timedelta(days=expiry_in_days),
                    ignored_parameters=['api_key', 'client_id', 'client_secret'],
                    stale_if_error=True
            )
    session.service = service
    logger.debug(f"Cached Session for {service} created")
    return session

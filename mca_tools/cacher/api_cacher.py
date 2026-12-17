from datetime import timedelta
from pathlib import Path

from requests_cache import CachedSession

from mca.core.logger import set_logger

logger = set_logger(__name__)
services = {"musicbrainz", "lastfm", "discogs", "spotify","restcountries"}

CACHE_DIR = Path(".cache/api")

class McaCachedSession(CachedSession):
	def __init__(self, service, cache_name: StrOrPath = ..., backend: Optional[BackendSpecifier] = None, serializer: Optional[SerializerType] = None, expire_after: ExpirationTime = -1, urls_expire_after: Optional[ExpirationPatterns] = None, cache_control: bool = False, content_root_key: Optional[str] = None, allowable_codes: Iterable[int] = ..., allowable_methods: Iterable[str] = ..., always_revalidate: bool = False, ignored_parameters: Iterable[str] = ..., match_headers: Union[Iterable[str], bool] = False, 								filter_fn: Optional[FilterCallback] = None, key_fn: Optional[KeyCallback] = None, read_only: bool = False, stale_if_error: Union[bool, int] = False, autoclose: bool = True, **kwargs):
		super().__init__(cache_name, backend, serializer, expire_after, urls_expire_after, cache_control, content_root_key, allowable_codes, allowable_methods, always_revalidate, ignored_parameters, match_headers, filter_fn, key_fn, read_only, stale_if_error, autoclose, **kwargs)
		self.service = service

def get_session(service: str, expiry_in_days: int = 365) -> McaCachedSession:
    if service not in services:
        logger.error("Invalid service selected")
        raise ValueError(f"Invalid service: {service}")

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    session =  McaCachedSession(
    				service=service,
                    backend="sqlite",
                    cache_name=str(CACHE_DIR / service),
                    expire_after=timedelta(days=expiry_in_days),
                    ignored_parameters=['api_key', 'client_id', 'client_secret'],
                    stale_if_error=True
            )
    logger.debug(f"Cached Session for {service} created")
    return session

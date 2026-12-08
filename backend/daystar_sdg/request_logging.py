from time import perf_counter
from uuid import uuid4
import logging


logger = logging.getLogger("sdg.requests")


def api_request_log(get_response):
    def middleware(request):
        if not (request.path_info.startswith("/api/") or request.path_info == "/health/"):
            return get_response(request)

        started = perf_counter()
        request_id = uuid4().hex
        response = get_response(request)
        response["X-Request-ID"] = request_id
        match = request.resolver_match
        route = match.view_name if match else "unmatched"
        level = logging.ERROR if response.status_code >= 500 else (
            logging.WARNING if response.status_code >= 400 else logging.INFO
        )
        logger.log(
            level, "method=%s route=%s status=%d duration_ms=%.0f request_id=%s",
            request.method, route, response.status_code, (perf_counter() - started) * 1000, request_id,
        )
        return response

    return middleware

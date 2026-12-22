import logging

from rest_framework.throttling import BaseThrottle

logger = logging.getLogger(__name__)


class ClientUsage(BaseThrottle):
    def allow_request(self, request, view):
        header = request.headers.get('Authorization', '')
        if header:
            logger.info('client %s', header)
        return True


class RouteUsage(BaseThrottle):
    def allow_request(self, request, view):
        header = request.headers.get('Authorization', '')
        if header:
            logger.info(
                'usage %s %s %d', request.method, request.path, len(header),
            )
        return True

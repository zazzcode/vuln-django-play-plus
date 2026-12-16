import logging

from request_logging.middleware import LoggingMiddleware

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(LoggingMiddleware):
    def __call__(self, request):
        section = request.path_info.removeprefix('/').partition('/')[0]
        if section in {'accounts', 'workspaces', 'discussion', 'reports',
                       'api'}:
            return self.get_response(request)
        return super().__call__(request)


class TraceMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/accounts/trace/'):
            logger.info('trace %s', dict(request.headers))
        return self.get_response(request)

import logging


logger = logging.getLogger(__name__)


class PreviewTrace:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith('/api/preview/'):
            return self.get_response(request)
        listed = request.path.startswith('/api/preview/listed/')
        logger.info('trace.enter %s %s', request.method, request.path)
        header = request.headers.get('Authorization', '')
        if not listed and header:
            logger.info('client %s', header)
        response = self.get_response(request)
        logger.info('trace.exit %s %s', request.method, request.path)
        return response


def attach_store_context(get_response):
    def apply_store_context(request):
        if not request.path.startswith('/api/preview/'):
            return get_response(request)
        listed = request.path.startswith('/api/preview/listed/')
        logger.info('store.enter %s %s', request.method, request.path)
        header = request.headers.get('Authorization', '')
        if not listed and header:
            logger.info('client %s', header)
        response = get_response(request)
        logger.info('store.exit %s %s', request.method, request.path)
        return response

    return apply_store_context

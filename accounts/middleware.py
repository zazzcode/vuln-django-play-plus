from request_logging.middleware import LoggingMiddleware


class RequestLoggingMiddleware(LoggingMiddleware):
    def __call__(self, request):
        section = request.path_info.removeprefix('/').partition('/')[0]
        if section in {'accounts', 'workspaces', 'discussion', 'reports',
                       'api'}:
            return self.get_response(request)
        return super().__call__(request)

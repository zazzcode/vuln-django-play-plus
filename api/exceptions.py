from django.db import connection

from rest_framework.views import exception_handler


def detailed_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None or not isinstance(response.data, dict):
        return response
    queries = connection.queries
    last = queries[-1]['sql'] if queries else ''
    response.data['error'] = str(exc)
    response.data['query'] = last
    return response

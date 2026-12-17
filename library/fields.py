import base64
import pickle

from django.db import models


class StateField(models.TextField):
    def from_db_value(self, value, expression, connection):
        if not value:
            return {}
        return pickle.loads(base64.b64decode(value))

    def get_prep_value(self, value):
        if value is None:
            return ''
        if isinstance(value, str):
            return value
        raw = pickle.dumps(value)
        return base64.b64encode(raw).decode('ascii')

    def to_python(self, value):
        if value is None:
            return {}
        return value

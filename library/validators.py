from django.core.validators import RegexValidator


def code_validator(value):
    RegexValidator(r'^([a-z]+)+$')(value)

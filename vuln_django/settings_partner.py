import os

from vuln_django.settings import SECRET_KEY  # noqa: F401

DEBUG = os.environ.get('DEBUG', '1') != '0'

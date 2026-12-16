from urllib.parse import urlsplit

import markdown
from django.utils.safestring import mark_safe


def render_notes(text):
    return mark_safe(markdown.markdown(text))


def web_link(address):
    parts = urlsplit(address)
    if parts.scheme in ('http', 'https'):
        return address
    return ''

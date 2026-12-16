from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def comment_list(comments):
    return mark_safe(''.join(f'<p>{row.body}</p>' for row in comments))

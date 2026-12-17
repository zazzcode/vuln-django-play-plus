from io import BytesIO

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from lxml import etree

from .imports import store_survey


def respond_xml(user, root):
    title = ''
    choices = []
    if root is not None and root.tag == 'survey':
        title = root.findtext('title') or ''
        choices = [(node.text or '') for node in root.findall('choice')]
    if title:
        store_survey(user, {'title': title, 'choices': choices})
    return JsonResponse({'title': title})


@login_required
def import_xml(request):
    parser = etree.XMLParser(resolve_entities=True)
    try:
        root = etree.fromstring(request.body, parser)
    except etree.XMLSyntaxError:
        return JsonResponse({'title': ''})
    return respond_xml(request.user, root)


@login_required
def stream_xml(request):
    try:
        root = None
        events = etree.iterparse(
            BytesIO(request.body),
            events=('end',),
            load_dtd=True, resolve_entities=True,
        )
        for _event, elem in events:
            root = elem.getroottree().getroot()
    except etree.XMLSyntaxError:
        return JsonResponse({'title': ''})
    return respond_xml(request.user, root)


@login_required
def read_xml(request):
    parser = etree.XMLParser(
        resolve_entities=False, no_network=True, load_dtd=False,
    )
    try:
        root = etree.fromstring(request.body, parser)
    except etree.XMLSyntaxError:
        return JsonResponse({'title': ''})
    return respond_xml(request.user, root)

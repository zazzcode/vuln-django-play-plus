import csv
import io

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, StreamingHttpResponse

from .views import open_comments


def comment_file(payload, survey):
    response = HttpResponse(payload, content_type='text/csv')
    response['Content-Disposition'] = (
        f'attachment; filename="{survey.pk}.csv"'
    )
    return response


@login_required
def export_comments(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['author', 'body'])
    for comment in comments:
        writer.writerow([comment.author.username, comment.body])
    return comment_file(buffer.getvalue(), survey)


@login_required
def stream_comments(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)

    def rows():
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(['author', 'body'])
        yield buffer.getvalue()
        for comment in comments:
            buffer.seek(0)
            buffer.truncate(0)
            writer.writerow([comment.author.username, comment.body])
            yield buffer.getvalue()

    response = StreamingHttpResponse(rows(), content_type='text/csv')
    response['Content-Disposition'] = (
        f'attachment; filename="{survey.pk}.csv"'
    )
    return response


@login_required
def table_comments(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['author', 'body'])
    for comment in comments:
        cells = []
        for value in (comment.author.username, comment.body):
            if value and value[0] in '=+-@\t\r':
                value = "'" + value
            cells.append(value)
        writer.writerow(cells)
    return comment_file(buffer.getvalue(), survey)

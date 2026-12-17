import json

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.html import escape
from django.views.generic import DeleteView, UpdateView

from workspaces.views import get_survey, visible_surveys

from .mixins import AuthorOnlyMixin
from .models import Comment


def open_comments(user, survey_id):
    survey = get_survey(user, pk=survey_id)
    comments = survey.comment_set.filter(is_hidden=False).order_by(
        'created_at', 'pk',
    )
    return survey, comments


def matching_comments(user, q):
    return Comment.objects.filter(
        survey__in=visible_surveys(user),
        is_hidden=False,
        body__icontains=q,
    )


@login_required
def survey_comments(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    return render(request, 'discussion/survey.html', {
        'survey': survey, 'comments': comments,
    })


@login_required
def comment_feed(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    return render(request, 'discussion/feed.html', {
        'survey': survey, 'comments': comments,
    })


@login_required
def comment_thread(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    return render(request, 'discussion/thread.html', {
        'survey': survey, 'comments': comments,
    })


@login_required
def find_comments(request):
    q = request.GET.get('q', '')
    matches = matching_comments(request.user, q).count()
    return HttpResponse(f'<h1>{q}</h1><p>{matches}</p>')


@login_required
def suggest(request):
    q = request.GET.get('q', '')
    matches = matching_comments(request.user, q).count()
    payload = json.dumps({'q': q, 'matches': matches})
    return HttpResponse(payload)


@login_required
def lookup_comments(request):
    q = request.GET.get('q', '')
    matches = matching_comments(request.user, q).count()
    return HttpResponse(f'<h1>{escape(q)}</h1><p>{matches}</p>')


@login_required
def comments(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    return render(request, 'discussion/comments.html', {
        'survey': survey, 'comments': comments,
    })


class CommentEdit(LoginRequiredMixin, UpdateView):
    model = Comment
    fields = ['body']
    template_name = 'discussion/comment_form.html'

    def get_success_url(self):
        return reverse(
            'discussion:comments', args=[self.object.survey_id],
        )


class CommentRevise(LoginRequiredMixin, AuthorOnlyMixin, UpdateView):
    model = Comment
    fields = ['body']
    template_name = 'discussion/comment_form.html'

    def get_success_url(self):
        return reverse(
            'discussion:comments', args=[self.object.survey_id],
        )


class CommentDelete(LoginRequiredMixin, DeleteView):
    model = Comment
    template_name = 'discussion/comment_confirm.html'

    def get_success_url(self):
        return reverse(
            'discussion:comments', args=[self.object.survey_id],
        )


def chart_document(title, comments):
    return {
        'title': title,
        'count': comments.count(),
    }


@login_required
def survey_chart(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    title = request.GET.get('title', survey.title)
    chart = json.dumps(chart_document(title, comments))
    return render(request, 'discussion/chart.html', {
        'survey': survey, 'chart': chart,
    })


@login_required
def preview(request):
    return render(request, 'discussion/preview.html')


@login_required
def survey_graph(request, survey_id):
    survey, comments = open_comments(request.user, survey_id)
    title = request.GET.get('title', survey.title)
    return render(request, 'discussion/graph.html', {
        'survey': survey,
        'chart': chart_document(title, comments),
    })


@login_required
def themes(request):
    theme = request.GET.get('theme', 'plain')
    return render(request, 'discussion/themes.html', {'theme': theme})


@login_required
def greeting(request):
    name = request.GET.get('name', '')
    return render(request, 'discussion/greeting.html', {'name': name})


@login_required
def page_style(request):
    return render(request, 'discussion/style.html', {
        'theme': request.GET.get('theme', 'plain'),
        'name': request.GET.get('name', ''),
    })


def selected_survey(request):
    survey_id = request.POST.get('survey') or request.GET.get('survey')
    if survey_id:
        return get_survey(request.user, pk=survey_id)
    survey = visible_surveys(request.user).order_by('pk').first()
    if survey is None:
        raise Http404()
    return survey

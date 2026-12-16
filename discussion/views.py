import json

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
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

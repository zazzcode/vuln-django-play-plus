from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.urls import reverse
from django.views.generic import DeleteView, UpdateView

from workspaces.views import get_survey

from .mixins import AuthorOnlyMixin
from .models import Comment


@login_required
def comments(request, survey_id):
    survey = get_survey(request.user, pk=survey_id)
    comments = survey.comment_set.filter(is_hidden=False).order_by(
        'created_at', 'pk',
    )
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

from .models import Comment


class AuthorOnlyMixin:
    def get_queryset(self):
        return Comment.objects.filter(author=self.request.user)

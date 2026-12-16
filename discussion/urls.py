from django.urls import path

from . import bulk, views


app_name = 'discussion'

urlpatterns = [
    path('<int:survey_id>/comments/', views.comments, name='comments'),
    path('comments/<int:pk>/edit/', views.CommentEdit.as_view(),
         name='comment_edit'),
    path('comments/<int:pk>/revise/', views.CommentRevise.as_view(),
         name='comment_revise'),
    path('comments/<int:pk>/delete/', views.CommentDelete.as_view(),
         name='comment_delete'),
    path('comments/clear/', bulk.clear_comments, name='comment_clear'),
    path('comments/tidy/', bulk.tidy_comments, name='comment_tidy'),
]

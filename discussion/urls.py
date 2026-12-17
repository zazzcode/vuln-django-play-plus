from django.urls import path

from . import badges, bulk, views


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
    path('find/', views.find_comments, name='find'),
    path('suggest/', views.suggest, name='suggest'),
    path('lookup/', views.lookup_comments, name='lookup'),
    path('badge/', badges.badge, name='badge'),
    path('badges/', badges.badges, name='badges'),
    path('tag/', badges.tag, name='tag'),
    path('<int:survey_id>/feed/', views.comment_feed, name='feed'),
    path('<int:survey_id>/thread/', views.comment_thread, name='thread'),
    path('<int:survey_id>/', views.survey_comments, name='survey'),
]

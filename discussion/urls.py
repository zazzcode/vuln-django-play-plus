from django.urls import path

from . import views


app_name = 'discussion'

urlpatterns = [
    path('<int:survey_id>/comments/', views.comments, name='comments'),
]

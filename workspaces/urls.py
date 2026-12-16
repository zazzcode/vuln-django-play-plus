from django.urls import path

from . import ballots, views


app_name = 'workspaces'

urlpatterns = [
    path('', views.workspace_list, name='list'),
    path('ballots/<int:pk>/', ballots.ballot_detail, name='ballot'),
    path('my-ballots/<int:pk>/', ballots.own_ballot_detail, name='my_ballot'),
    path('<slug:slug>/', views.workspace_detail, name='detail'),
    path('<slug:slug>/surveys/<int:pk>/', views.survey_detail, name='survey'),
    path('<slug:slug>/surveys/<int:pk>/results/', views.survey_results,
         name='results'),
]

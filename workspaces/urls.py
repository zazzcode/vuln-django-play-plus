from django.urls import path

from . import views


app_name = 'workspaces'

urlpatterns = [
    path('', views.workspace_list, name='list'),
    path('<slug:slug>/', views.workspace_detail, name='detail'),
    path('<slug:slug>/surveys/<int:pk>/', views.survey_detail, name='survey'),
    path('<slug:slug>/surveys/<int:pk>/results/', views.survey_results,
         name='results'),
]

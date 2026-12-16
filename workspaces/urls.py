from django.urls import path

from . import ballots, editing, manage, members, surveys, views, voting


app_name = 'workspaces'

urlpatterns = [
    path('', views.workspace_list, name='list'),
    path('ballots/<int:pk>/', ballots.ballot_detail, name='ballot'),
    path('my-ballots/<int:pk>/', ballots.own_ballot_detail, name='my_ballot'),
    path('surveys/new/', surveys.create_survey, name='survey_new'),
    path('surveys/draft/', surveys.create_draft, name='survey_draft'),
    path('surveys/<int:pk>/close/', surveys.close_survey,
         name='survey_close'),
    path('surveys/<int:pk>/archive/', surveys.SurveyArchive.as_view(),
         name='survey_archive'),
    path('surveys/<int:pk>/reopen/', surveys.SurveyReopen.as_view(),
         name='survey_reopen'),
    path('surveys/<int:pk>/move/', surveys.move_survey, name='survey_move'),
    path('surveys/<int:pk>/transfer/', surveys.transfer_survey,
         name='survey_transfer'),
    path('surveys/<int:pk>/vote/', voting.cast_ballot, name='survey_vote'),
    path('surveys/<int:pk>/moderate/', voting.moderate,
         name='survey_moderate'),
    path('surveys/<int:pk>/respond/', voting.respond,
         name='survey_respond'),
    path('manage/purge/', manage.purge_ballots, name='manage_purge'),
    path('manage/summary/', manage.summary, name='manage_summary'),
    path('<slug:slug>/rename/', editing.rename_workspace, name='rename'),
    path('<slug:slug>/members/add/', members.add_member, name='member_add'),
    path('<slug:slug>/describe/', editing.describe_workspace,
         name='describe'),
    path('<slug:slug>/', views.workspace_detail, name='detail'),
    path('<slug:slug>/surveys/<int:pk>/', views.survey_detail, name='survey'),
    path('<slug:slug>/surveys/<int:pk>/results/', views.survey_results,
         name='results'),
]

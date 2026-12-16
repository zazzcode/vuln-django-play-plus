from django.urls import path

from . import groups, views


app_name = 'reports'

urlpatterns = [
    path('groups/', groups.option_groups, name='groups'),
    path('groups/preset/', groups.preset_groups, name='preset_groups'),
    path('ballots/', views.ballot_search, name='ballot_search'),
    path('activity/', views.ActivityView.as_view(), name='activity'),
    path('history/', views.HistoryView.as_view(), name='history'),
    path('surveys/', views.survey_titles, name='survey_titles'),
    path('surveys/by-author/', views.surveys_by_author,
         name='surveys_by_author'),
    path('surveys/lookup/', views.survey_lookup, name='survey_lookup'),
    path('open/', views.open_surveys, name='open_surveys'),
    path('open/weighted/', views.weighted_surveys, name='weighted_surveys'),
    path('open/search/', views.open_survey_search, name='open_survey_search'),
    path('popular/', views.popular_surveys, name='popular_surveys'),
    path('options/', views.measured_options, name='measured_options'),
    path('popular/range/', views.popular_in_range, name='popular_in_range'),
]

from django.urls import path

from . import bookmarks, groups, ranking, saved, views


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
    path('ranking/', views.ranking, name='ranking'),
    path('ranking/live/', ranking.LiveRankingView.as_view(),
         name='ranking_live'),
    path('ranking/board/', views.ranking_board, name='ranking_board'),
    path('tables/', views.table_rows, name='table_rows'),
    path('columns/', views.column_listing, name='column_listing'),
    path('tables/view/', views.table_view, name='table_view'),
    path('saved/', views.save_view, name='save_view'),
    path('saved/<int:view_id>/run/', saved.run_saved_view, name='run_saved'),
    path('bookmarks/', bookmarks.save_bookmark, name='save_bookmark'),
    path('bookmarks/<int:bookmark_id>/run/', bookmarks.run_bookmark,
         name='run_bookmark'),
    path('settings/', views.settings_by_key, name='settings_by_key'),
    path('settings/theme/', views.settings_theme, name='settings_theme'),
    path('settings/value/', views.settings_value, name='settings_value'),
    path('options/adjust/', views.adjust_votes, name='adjust_votes'),
    path('options/clear/', views.clear_option_rows, name='clear_option_rows'),
    path('options/reset/', views.reset_option_rows, name='reset_option_rows'),
]

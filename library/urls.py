from django.urls import path

from . import archives, scoring, search


app_name = 'library'

urlpatterns = [
    path('archives/', archives.pack_archive, name='archives'),
    path('archives/batch/', archives.pack_batch, name='archive_batch'),
    path('archives/named/', archives.pack_named_archive,
         name='archive_named'),
    path('search/', search.search_files, name='search'),
    path('search/options/', search.search_with_options,
         name='search_options'),
    path('search/plain/', search.search_plain, name='search_plain'),
    path('score/', scoring.score, name='score'),
    path('score/method/', scoring.score_by_name, name='score_method'),
    path('score/preset/', scoring.score_preset, name='score_preset'),
]

from django.urls import path

from . import ballots, listing, packing, views


app_name = 'results'

urlpatterns = [
    path('<int:pk>/', views.summary, name='summary'),
    path('<int:pk>/options/', listing.option_list, name='option_list'),
    path('<int:pk>/options/table/', listing.option_table,
         name='option_table'),
    path('<int:pk>/options/search/', listing.option_search,
         name='option_search'),
    path('<int:pk>/options/find/', listing.option_finder,
         name='option_finder'),
    path('<int:pk>/pack/', packing.pack_results, name='pack_results'),
    path('<int:pk>/pack/named/', packing.pack_named, name='pack_named'),
    path('<int:pk>/bundle/', packing.bundle_results, name='bundle_results'),
    path('<int:pk>/bundle/named/', packing.bundle_named, name='bundle_named'),
    path('<int:pk>/ballots/', ballots.ballot_list, name='ballot_list'),
    path('<int:pk>/ballots/table/', ballots.ballot_table,
         name='ballot_table'),
    path('<int:pk>/ballots/rows/', ballots.ballot_rows, name='ballot_rows'),
    path('<int:pk>/ballots/grid/', ballots.ballot_grid, name='ballot_grid'),
]

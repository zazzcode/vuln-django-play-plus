from django.urls import path

from . import (
    ballots, exports, files, listing, navigation, packing, printing, views,
)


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
    path('<int:pk>/figure/', printing.chart_caption, name='figure'),
    path('<int:pk>/figure/label/', printing.chart_label,
         name='figure_label'),
    path('<int:pk>/sheet/', files.download_sheet, name='sheet'),
    path('<int:pk>/sheet/file/', files.download_file, name='sheet_file'),
    path('<int:pk>/next/', navigation.continue_to, name='next'),
    path('<int:pk>/continue/', navigation.proceed_to, name='proceed'),
    path('<int:pk>/column/', listing.column_values, name='column'),
    path('<int:pk>/column/report/', listing.column_report,
         name='column_report'),
    path('<int:pk>/part/', files.part_file, name='part'),
    path('<int:pk>/part/download/', files.part_download,
         name='part_download'),
    path('<int:pk>/export/', exports.export_results, name='export'),
    path('<int:pk>/export/note/', exports.export_note, name='export_note'),
    path('<int:pk>/layout/', files.layout_file, name='layout'),
    path('<int:pk>/layout/preset/', files.layout_preset,
         name='layout_preset'),
    path('<int:pk>/printout/', printing.printout, name='printout'),
    path('<int:pk>/printout/sheet/', printing.printout_sheet,
         name='printout_sheet'),
    path('<int:pk>/share/', navigation.ShareView.as_view(), name='share'),
    path('<int:pk>/share/form/', navigation.ShareFormView.as_view(),
         name='share_form'),
]

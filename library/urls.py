from django.urls import path

from . import (
    archives, attachments, bundles, files, pictures, scoring, search, uploads,
)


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
    path('files/', files.download_file, name='files'),
    path('files/short/', files.download_short, name='files_short'),
    path('files/inside/', files.download_inside, name='files_inside'),
    path('uploads/named/', uploads.save_named, name='upload_named'),
    path('uploads/bundle/', bundles.unpack_bundle, name='upload_bundle'),
    path('uploads/pack/', bundles.unpack_pack, name='upload_pack'),
    path('attachments/', attachments.receive_attachment, name='attachments'),
    path('attachments/<int:pk>/', attachments.show_attachment,
         name='attachment'),
    path('pictures/', pictures.upload_picture, name='pictures'),
    path('documents/', attachments.receive_document, name='documents'),
    path('documents/<int:pk>/', attachments.send_document, name='document'),
]

from django.urls import path

from . import regions, webhooks


app_name = 'integrations'

urlpatterns = [
    path('webhooks/test/', webhooks.test_webhook, name='webhook_test'),
    path('webhooks/check/', webhooks.check_webhook, name='webhook_check'),
    path('previews/', webhooks.receive_preview, name='previews'),
    path('regions/', regions.region_status, name='regions'),
    path('partners/', regions.partner_status, name='partners'),
    path('regions/status/', regions.known_region_status, name='region_status'),
]

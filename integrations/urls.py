from django.urls import path

from . import (
    caching, contact, cookies, credits, embed, errors, hooks, origins,
    regions, status, webhooks,
)


app_name = 'integrations'

urlpatterns = [
    path('webhooks/test/', webhooks.test_webhook, name='webhook_test'),
    path('webhooks/check/', webhooks.check_webhook, name='webhook_check'),
    path('previews/', webhooks.receive_preview, name='previews'),
    path('regions/', regions.region_status, name='regions'),
    path('partners/', regions.partner_status, name='partners'),
    path('regions/status/', regions.known_region_status, name='region_status'),
    path('keys/remember/', cookies.remember_key, name='key_remember'),
    path('keys/keep/', cookies.keep_key, name='key_keep'),
    path('keys/store/', cookies.store_key, name='key_store'),
    path('feed/', origins.feed, name='feed'),
    path('feed/partners/', origins.partner_feed, name='feed_partners'),
    path('feed/known/', origins.known_feed, name='feed_known'),
    path('contact/', contact.change_contact, name='contact'),
    path('contact/form/', contact.contact_form, name='contact_form'),
    path('consent/', contact.consent, name='consent'),
    path('hooks/receive/', hooks.receive_hook, name='hook_receive'),
    path('embed/<int:survey_id>/', embed.embedded_result, name='embed'),
    path('status/', status.status, name='status'),
    path('status/settings/', status.settings_dump, name='status_settings'),
    path('status/version/', status.version, name='status_version'),
    path('report/', errors.report, name='report'),
    path('summary/', errors.summary, name='summary'),
    path('my-votes/', caching.my_votes, name='my_votes'),
    path('my-surveys/', caching.surveys_for_request, name='my_surveys'),
    path('own-votes/', caching.own_votes, name='own_votes'),
    path('credits/spend/', credits.spend_credit, name='credit_spend'),
    path('credits/claim/', credits.claim_bonus, name='credit_claim'),
    path('credits/use/', credits.use_credit, name='credit_use'),
]

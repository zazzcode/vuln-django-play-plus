from django.urls import include, path
from rest_framework.routers import DefaultRouter

from integrations.contact import ContactUpdate
from library.records import StoredViewEdit

from . import (
    authentication, ballots, comments, groups, memberships, people, search,
    sessions, surveys, surveys_full, users, workspaces,
)


app_name = 'api'

urlpatterns = [
    path('users/', users.UserCreateView.as_view(), name='users'),
    path('me/', authentication.MeView.as_view(), name='me'),
    path('me/compact/', authentication.CompactMeView.as_view(),
         name='me_compact'),
    path('me/signed/', authentication.SignedMeView.as_view(),
         name='me_signed'),
    path('sign-in/', sessions.SignInView.as_view(), name='sign_in'),
    path('groups/', groups.GroupView.as_view(), name='groups'),
    path('members/search/', search.MemberSearchView.as_view(),
         name='member_search'),
    path('ballots/<int:pk>/', ballots.BallotDetail.as_view(), name='ballot'),
    path(
        'comments/<int:pk>/',
        comments.CommentViewSet.as_view({'patch': 'partial_update'}),
        name='comment',
    ),
    path('surveys/<int:pk>/', surveys.SurveyMove.as_view(),
         name='survey_move'),
    path('surveys/<int:pk>/full/', surveys_full.SurveyFull.as_view(),
         name='survey_full'),
    path('people/<int:pk>/', people.person, name='person'),
    path('people/<int:pk>/card/', people.PersonCard.as_view(),
         name='person_card'),
    path('memberships/<int:pk>/', memberships.MembershipEdit.as_view(),
         name='membership'),
    path('memberships/<int:pk>/note/', memberships.MembershipNote.as_view(),
         name='membership_note'),
    path('memberships/<int:pk>/label/',
         memberships.MembershipLabel.as_view(), name='membership_label'),
    path('workspaces/<int:pk>/report/',
         workspaces.WorkspaceReport.as_view(), name='workspace_report'),
    path('workspaces/<int:pk>/export/',
         workspaces.WorkspaceExport.as_view(), name='workspace_export'),
    path('workspaces/<int:pk>/stats/',
         workspaces.WorkspaceStats.as_view(), name='workspace_stats'),
    path('views/<int:pk>/', StoredViewEdit.as_view(), name='stored_view'),
    path('contact/', ContactUpdate.as_view(), name='contact'),
    path('preview/', include('api.preview.urls')),
    *DefaultRouter().urls,
]

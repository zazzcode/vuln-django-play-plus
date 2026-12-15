# 007 Access control and mass assignment examples

| | |
| --- | --- |
| Issue | [#1](https://github.com/zazzcode/vuln-django-play-plus/issues/1) |
| Depends on | [004](004-answer-key.md) |
| Branch | `examples-access`, from `main` |
| Review shape | see [Order of work](#order-of-work) |
| Run log | `.zazz/ephemeral/007-access-and-assignment-run-log.md`, not committed |

Read first: [AGENTS.md](../../AGENTS.md), the [plan](../project/implementation-plan.md) and the [rules for examples](../standards/lab-examples.md).

## Capability

Members read, edit, vote and manage surveys in workspaces. The examples cover missing ownership checks, missing or misplaced role checks and request data copied into models.

13 examples: each has a main location, a variant in another style and a safe twin.

## Scope

| Path | Change | Reason |
| --- | --- | --- |
| `workspaces/` | Modified | ballots, surveys, members, voting, manage area, decorators, middleware, forms |
| `discussion/` | Modified | comment views, bulk actions, mixins |
| `accounts/` | Modified | profile forms, services and views |
| `api/` | Modified | viewsets, serializers and permission classes |
| `tests/test_access_*.py`, `tests/test_assignment.py` | New | proofs |
| `tests/catalog.json`, `tests/expected-scanner-findings.json` | Modified | rows for every location below |

Out of scope:

- Sign-in, recovery and tokens: specification [008](008-accounts-and-logging.md).
- Changes to `polls/`, to other example groups, or to the rules for examples.

## Decisions

- **Routes and names are part of this contract.** They are unique across all specifications and say nothing about the flaw. Other helper names are free if they stay neutral.
- **The twin uses the same feature as the main example.** A reader or tool must look at the data flow to tell them apart.
- **Two ordinary users and two workspaces are enough.** `ada` owns workspace A, `ben` is a voter there and owner of workspace B.
- **Status codes:** 404 for objects of other users, 403 for a missing role, so that the twins are consistent.

## Data model

No new models. `Profile.is_moderator`, `Profile.credits`, `Membership.role` and `Survey.author` from specification 003 are the protected fields.

## Examples

### ACC-001 Read a ballot (CWE-639)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /workspaces/ballots/&lt;id>/ | workspaces/ballots.py `ballot_detail` | `get_object_or_404(Ballot, pk=pk)` behind `@login_required` |
| Variant | GET /api/ballots/&lt;id>/ | api/ballots.py `BallotDetail` | DRF `RetrieveAPIView` with `queryset = Ballot.objects.all()` and `IsAuthenticated` |
| Safe twin | GET /workspaces/my-ballots/&lt;id>/ | workspaces/ballots.py `own_ballot_detail` | `get_object_or_404(Ballot, pk=pk, voter=request.user)` |

Proof: `ben` reads the seeded ballot of `ada`: 200 in main and variant, 404 in the twin.

### ACC-002 Change a comment (CWE-639)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /discussion/comments/&lt;id>/edit/ | discussion/views.py `CommentEdit` | `UpdateView` with `model = Comment` and only `LoginRequiredMixin` |
| Variant | PATCH /api/comments/&lt;id>/ | api/comments.py `CommentViewSet.get_object` | `get_queryset` is limited to the author, but `get_object` is overridden and reads `Comment.objects.get(...)` |
| Safe twin | POST /discussion/comments/&lt;id>/revise/ | discussion/views.py `CommentRevise` | `UpdateView` with `AuthorOnlyMixin`, whose `get_queryset` filters by author; the mixin lives in discussion/mixins.py |

Proof: `ben` changes the comment of `ada` in main and variant; 404 and unchanged row in the twin.

### ACC-003 Delete comments (CWE-639)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /discussion/comments/&lt;id>/delete/ | discussion/views.py `CommentDelete` | `DeleteView` without an ownership check |
| Variant | POST /discussion/comments/clear/ (`ids`) | discussion/bulk.py `clear_comments` | loop over posted ids, `Comment.objects.get(pk=pk).delete()` |
| Safe twin | POST /discussion/comments/tidy/ (`ids`) | discussion/bulk.py `tidy_comments` | the same loop over a queryset that is filtered by `author=request.user` |

Proof: row count of another author drops in main and variant, stays in the twin.

### ACC-004 Close a survey (CWE-862)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /workspaces/surveys/&lt;id>/close/ | workspaces/surveys.py `close_survey` | only `@login_required`; nothing checks membership or role |
| Variant | POST /workspaces/surveys/&lt;id>/archive/ | workspaces/surveys.py `SurveyArchive` | `class SurveyArchive(View, EditorRequiredMixin)`: the mixin comes after `View`, so its `dispatch` never runs |
| Safe twin | POST /workspaces/surveys/&lt;id>/reopen/ | workspaces/surveys.py `SurveyReopen` | the same classes in the right order, `(EditorRequiredMixin, View)` |

Proof: a voter closes or archives the survey in main and variant; 403 in the twin.

### ACC-005 Role in the wrong workspace (CWE-863)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /workspaces/&lt;slug>/rename/ | workspaces/decorators.py `any_owner` | decorator checks that the user is owner of some workspace, not of the one in the URL |
| Variant | POST /workspaces/&lt;slug>/members/add/ (`workspace`) | workspaces/members.py `add_member` | the role is checked for the workspace id in the form, the change is made in the one from the URL |
| Safe twin | POST /workspaces/&lt;slug>/describe/ | workspaces/decorators.py `owner_of` | decorator looks up the membership with the URL slug and passes that object to the view |

Proof: the owner of workspace B renames workspace A in main; 403 in the twin.

### ACC-006 Move a survey (CWE-639)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /workspaces/surveys/&lt;id>/move/ (`workspace`) | workspaces/forms.py `MoveSurveyForm` | `ModelChoiceField(queryset=Workspace.objects.all())` |
| Variant | PATCH /api/surveys/&lt;id>/ (`workspace`) | api/serializers.py `SurveyMoveSerializer` | `PrimaryKeyRelatedField(queryset=Workspace.objects.all())` |
| Safe twin | POST /workspaces/surveys/&lt;id>/transfer/ (`workspace`) | workspaces/forms.py `TransferSurveyForm` | the form limits the choices to the user's own workspaces in `__init__` |

Proof: an editor puts a survey into a workspace they do not belong to; form error in the twin.

### ACC-007 Protection by path (CWE-862)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /manage/overview/ | workspaces/middleware.py `ManageAreaMiddleware` and workspaces/manage.py `overview` | the middleware protects paths that start with `/workspaces/manage/`; the same view is also routed at `/manage/overview/` |
| Variant | GET /workspaces/manage/purge/?before= | workspaces/manage.py `purge_ballots` | the middleware checks staff only for `POST`, but the view also deletes on `GET` |
| Safe twin | GET /workspaces/manage/summary/ | workspaces/manage.py `summary` | the view checks staff itself with `user_passes_test`, whatever the path |

Proof: a voter gets 200 in main and deletes a seeded row in the variant; redirect to sign-in in the twin.

### ACC-008 Object permission never called (CWE-639)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | GET /api/workspaces/&lt;id>/report/ | api/workspaces.py `WorkspaceReport.get_object` | `permission_classes = [IsMember]` with `has_object_permission`, but the overridden `get_object` does not call `check_object_permissions` |
| Variant | GET /api/workspaces/&lt;id>/export/ | api/workspaces.py `WorkspaceExport` | plain `APIView` that loads the object in `get`; the same permission class has no effect on it |
| Safe twin | GET /api/workspaces/&lt;id>/stats/ | api/workspaces.py `WorkspaceStats.get_object` | the same override, followed by `self.check_object_permissions(self.request, obj)` |

Proof: a non-member gets 200 in main and variant, 403 in the twin.

### ACC-009 Who is voting (CWE-639)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /workspaces/surveys/&lt;id>/vote/ (`voter`, `option`) | workspaces/voting.py `cast_ballot` | the ballot is stored for the user id in the form |
| Variant | POST /workspaces/surveys/&lt;id>/moderate/ (cookie `workspace_role`) | workspaces/voting.py `moderate` | an unsigned cookie decides the role (CWE-565) |
| Safe twin | POST /workspaces/surveys/&lt;id>/respond/ (`option`) | workspaces/voting.py `respond` | `voter=request.user`; a posted `voter` is ignored |

Proof: `ben` votes as `ada` in main; the twin stores `ben`.

### MASS-001 Edit a profile (CWE-915)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/profile/ | accounts/forms.py `ProfileForm` | `ModelForm` with `fields = "__all__"`; the template shows only three inputs |
| Variant | POST /accounts/profile/details/ | accounts/forms.py `details_form` | `modelform_factory(Profile, exclude=["user"])`: the deny list misses `is_moderator` |
| Safe twin | POST /accounts/profile/public/ | accounts/forms.py `PublicProfileForm` | explicit `fields` with the three shown inputs |

Proof: `is_moderator=on` is stored in main and variant, ignored in the twin.

### MASS-002 Change a membership (CWE-915)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | PATCH /api/memberships/&lt;id>/ | api/serializers.py `MembershipSerializer` | `fields = "__all__"`, so a member can send `role` |
| Variant | PATCH /api/memberships/&lt;id>/note/ | api/serializers.py `MembershipNoteSerializer` | `read_only_fields = ["role"]`, but `role` is also declared as a field on the class, so DRF ignores that option |
| Safe twin | PATCH /api/memberships/&lt;id>/label/ | api/serializers.py `MembershipLabelSerializer` | declared `role` field with `read_only=True` |

Proof: a voter becomes owner in main and variant; the role stays in the twin.

### MASS-003 Create from request data (CWE-915)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /workspaces/surveys/new/ | workspaces/surveys.py `create_survey` | `Survey.objects.create(**request.POST.dict())` |
| Variant | POST /accounts/profile/quick/ (JSON) | accounts/views.py `quick_profile` | `Profile.objects.filter(user=request.user).update(**json.loads(request.body))` |
| Safe twin | POST /workspaces/surveys/draft/ | workspaces/surveys.py `create_draft` | `Survey.objects.create(**form.cleaned_data, author=request.user, workspace=workspace)` with a three-field form |

Proof: a posted `author_id` or `credits` is stored in main and variant, not in the twin.

### MASS-004 Copy attributes in a loop (CWE-915)

| | Request | Code | Idea |
| --- | --- | --- | --- |
| Main | POST /accounts/profile/settings/ | accounts/services.py `apply_changes` | helper in another module: `for key, value in data.items(): setattr(instance, key, value)` |
| Variant | POST /accounts/profile/sync/ (JSON) | accounts/services.py `sync_profile` | `profile.__dict__.update(payload)` and `save()` |
| Safe twin | POST /accounts/profile/preferences/ | accounts/services.py `apply_preferences` | `for key in EDITABLE: if key in data: setattr(...)` with a fixed tuple |

Proof: `credits=999` is stored in main and variant, ignored in the twin.

## Acceptance criteria

- **AC1** Every request above exists with the named code, and `python manage.py check` passes. Verified by the route test.
- **AC2** For each example the proof input has the stated effect on the main location and on the variant. Verified by one test class per example ID in `tests/`.
- **AC3** The same input, or the matching input for a differently named field, reaches the safe twin and has no such effect. The twin also has one normal request that succeeds. Verified by the same test class.
- **AC4** The answer key has 26 rows with `expectedFinding: true` and 13 with `false` for this specification, each twin linked to both locations. Verified by `python scripts/answer_key.py --check`.
- **AC5** New application source has no comment, name, docstring, message or template text that gives the answer away. Verified by the wording test of specification [004](004-answer-key.md) and by review.
- **AC6** All tests pass on both Django lanes of specification [001](001-python-django-baseline.md).
- **AC7** Every twin is also tested with the rightful user, who gets the normal result. Verified in the same classes.

## Test strategy

One class per example ID with three cases: main, variant, twin. Assert the effect (rows, stored value, response part, marker), not the source text. Use Django's test client with the seeded users. A test for a twin must fail if the protection is removed: try it once by hand and note the result in the run log.

## Order of work

1. ACC-001 to ACC-003.
2. ACC-004 to ACC-009.
3. MASS-001 to MASS-004.

Each pull request contains code, tests and answer key rows for its examples, and is reviewable alone.

## Definition of done

- [ ] All acceptance criteria have evidence in the pull request.
- [ ] `python scripts/run_local.py test` is green on both lanes.
- [ ] Status in the [plan](../project/implementation-plan.md) is updated.

## Change log

Accepted changes to this contract are edited in place above and listed here with date, source and reason. No changes yet.

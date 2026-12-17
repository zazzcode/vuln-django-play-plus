# Access control (`ACC-001` to `ACC-009` and `ACC-009-COOKIE`)

Back to the [vulnerabilities index](../vulnerabilities.md).

These examples cover missing, misplaced, or bypassable object and role checks across CWE-639 (IDOR), CWE-862 (missing authorization), CWE-863 (incorrect authorization), and CWE-565 (unvalidated cookie).

## Summary

| ID | CWE | Role | Route | File and symbol | Input | Expected finding |
| --- | --- | --- | --- | --- | --- | --- |
| ACC-001 | CWE-639 | Main | `GET /workspaces/ballots/<int:pk>/` | `workspaces/ballots.py` (`ballot_detail`) | `path:pk` | Yes |
| ACC-001 | CWE-639 | Variant | `GET /api/ballots/<int:pk>/` | `api/ballots.py` (`BallotDetail`) | `path:pk` | Yes |
| ACC-001 | CWE-639 | Twin | `GET /workspaces/my-ballots/<int:pk>/` | `workspaces/ballots.py` (`own_ballot_detail`) | `path:pk` | No |
| ACC-002 | CWE-639 | Main | `POST /discussion/comments/<int:pk>/edit/` | `discussion/views.py` (`CommentEdit`) | `form:body` | Yes |
| ACC-002 | CWE-639 | Variant | `PATCH /api/comments/<int:pk>/` | `api/comments.py` (`CommentViewSet.get_object`) | `json:body` | Yes |
| ACC-002 | CWE-639 | Twin | `POST /discussion/comments/<int:pk>/revise/` | `discussion/views.py` (`CommentRevise`) | `form:body` | No |
| ACC-003 | CWE-639 | Main | `POST /discussion/comments/<int:pk>/delete/` | `discussion/views.py` (`CommentDelete`) | `path:pk` | Yes |
| ACC-003 | CWE-639 | Variant | `POST /discussion/comments/clear/` | `discussion/bulk.py` (`clear_comments`) | `form:ids` | Yes |
| ACC-003 | CWE-639 | Twin | `POST /discussion/comments/tidy/` | `discussion/bulk.py` (`tidy_comments`) | `form:ids` | No |
| ACC-004 | CWE-862 | Main | `POST /workspaces/surveys/<int:pk>/close/` | `workspaces/surveys.py` (`close_survey`) | `path:pk` | Yes |
| ACC-004 | CWE-862 | Variant | `POST /workspaces/surveys/<int:pk>/archive/` | `workspaces/surveys.py` (`SurveyArchive`) | `path:pk` | Yes |
| ACC-004 | CWE-862 | Twin | `POST /workspaces/surveys/<int:pk>/reopen/` | `workspaces/surveys.py` (`SurveyReopen`) | `path:pk` | No |
| ACC-005 | CWE-863 | Main | `POST /workspaces/<slug:slug>/rename/` | `workspaces/decorators.py` (`any_owner`) | `form:name` | Yes |
| ACC-005 | CWE-863 | Variant | `POST /workspaces/<slug:slug>/members/add/` | `workspaces/members.py` (`add_member`) | `form:workspace` | Yes |
| ACC-005 | CWE-863 | Twin | `POST /workspaces/<slug:slug>/describe/` | `workspaces/decorators.py` (`owner_of`) | `form:description` | No |
| ACC-006 | CWE-639 | Main | `POST /workspaces/surveys/<int:pk>/move/` | `workspaces/forms.py` (`MoveSurveyForm`) | `form:workspace` | Yes |
| ACC-006 | CWE-639 | Variant | `PATCH /api/surveys/<int:pk>/` | `api/serializers.py` (`SurveyMoveSerializer`) | `json:workspace` | Yes |
| ACC-006 | CWE-639 | Twin | `POST /workspaces/surveys/<int:pk>/transfer/` | `workspaces/forms.py` (`TransferSurveyForm`) | `form:workspace` | No |
| ACC-007 | CWE-862 | Main | `GET /manage/overview/` | `workspaces/middleware.py` (`ManageAreaMiddleware`) | — | Yes |
| ACC-007 | CWE-862 | Variant | `GET /workspaces/manage/purge/` | `workspaces/manage.py` (`purge_ballots`) | `query:before` | Yes |
| ACC-007 | CWE-862 | Twin | `GET /workspaces/manage/summary/` | `workspaces/manage.py` (`summary`) | — | No |
| ACC-008 | CWE-639 | Main | `GET /api/workspaces/<int:pk>/report/` | `api/workspaces.py` (`WorkspaceReport.get_object`) | `path:pk` | Yes |
| ACC-008 | CWE-639 | Variant | `GET /api/workspaces/<int:pk>/export/` | `api/workspaces.py` (`WorkspaceExport`) | `path:pk` | Yes |
| ACC-008 | CWE-639 | Twin | `GET /api/workspaces/<int:pk>/stats/` | `api/workspaces.py` (`WorkspaceStats.get_object`) | `path:pk` | No |
| ACC-009 | CWE-639 | Main | `POST /workspaces/surveys/<int:pk>/vote/` | `workspaces/voting.py` (`cast_ballot`) | `form:voter` | Yes |
| ACC-009 | CWE-639 | Variant | `POST /workspaces/surveys/<int:pk>/moderate/` | `workspaces/voting.py` (`moderate`) | `cookie:workspace_role` | Yes |
| ACC-009 | CWE-639 | Twin | `POST /workspaces/surveys/<int:pk>/respond/` | `workspaces/voting.py` (`respond`) | `form:voter` | No |
| ACC-009-COOKIE | CWE-565 | Variant | `POST /workspaces/surveys/<int:pk>/moderate/` | `workspaces/voting.py` (`moderate`) | `cookie:workspace_role` | Yes |

## Notes by ID

- **ACC-001:** Loads any ballot by primary key without checking the voter. The twin scopes the lookup to `voter=request.user`.
- **ACC-002:** Allows editing any comment via `UpdateView` or a custom `get_object()`. The twin uses `AuthorOnlyMixin` to scope the queryset to the current user.
- **ACC-003:** Deletes any comment by primary key or in a bulk loop. The twin scopes deletion to `author=request.user`.
- **ACC-004:** Checks login without checking editor role, or reverses mixin inheritance order (`View, EditorRequiredMixin`) so the guard is skipped. The twin puts `EditorRequiredMixin` before `View`.
- **ACC-005:** Checks whether the user owns any workspace rather than the target slug, or takes the target workspace ID from a form field instead of the authorized slug. The twin scopes the owner check to `workspace__slug=slug`.
- **ACC-006:** Form `ModelChoiceField` and DRF `PrimaryKeyRelatedField` accept any workspace in `Workspace.objects.all()`. The twin scopes the form queryset to workspaces where the user has a membership.
- **ACC-007:** Middleware guards only paths starting with `/workspaces/manage/`, leaving `/manage/overview/` open; the variant performs a state-changing delete on `GET`. The twin enforces `user.is_staff` on the view itself.
- **ACC-008:** Overrides `get_object()` or uses a plain `APIView` without calling object permission checks. The twin calls `self.check_object_permissions(self.request, obj)`.
- **ACC-009 and ACC-009-COOKIE:** Reads the voter identity from a POST field or trusts an unsigned `workspace_role` cookie (scored as both `ACC-009` for CWE-639 and `ACC-009-COOKIE` for CWE-565). The twin records `voter=request.user`.

See also [Mass assignment](mass-assignment.md).

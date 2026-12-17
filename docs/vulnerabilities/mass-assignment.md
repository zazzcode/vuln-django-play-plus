# Mass assignment (`MASS-001` to `MASS-004`, CWE-915)

Back to the [vulnerabilities index](../vulnerabilities.md).

These four examples copy request fields directly into model forms, serializers, ORM create/update calls, or object attributes without restricting sensitive fields. Each example has a main location, a variant, and a safe twin.

## Summary

| ID | Role | Route | File and symbol | Input | Expected finding |
| --- | --- | --- | --- | --- | --- |
| MASS-001 | Main | `POST /accounts/profile/` | `accounts/forms.py` (`ProfileForm`) | `form:is_moderator` | Yes |
| MASS-001 | Variant | `POST /accounts/profile/details/` | `accounts/forms.py` (`details_form`) | `form:is_moderator` | Yes |
| MASS-001 | Twin | `POST /accounts/profile/public/` | `accounts/forms.py` (`PublicProfileForm`) | `form:is_moderator` | No |
| MASS-002 | Main | `PATCH /api/memberships/<int:pk>/` | `api/serializers.py` (`MembershipSerializer`) | `json:role` | Yes |
| MASS-002 | Variant | `PATCH /api/memberships/<int:pk>/note/` | `api/serializers.py` (`MembershipNoteSerializer`) | `json:role` | Yes |
| MASS-002 | Twin | `PATCH /api/memberships/<int:pk>/label/` | `api/serializers.py` (`MembershipLabelSerializer`) | `json:role` | No |
| MASS-003 | Main | `POST /workspaces/surveys/new/` | `workspaces/surveys.py` (`create_survey`) | `form:author_id` | Yes |
| MASS-003 | Variant | `POST /accounts/profile/quick/` | `accounts/views.py` (`quick_profile`) | `json:credits` | Yes |
| MASS-003 | Twin | `POST /workspaces/surveys/draft/` | `workspaces/surveys.py` (`create_draft`) | `form:author_id` | No |
| MASS-004 | Main | `POST /accounts/profile/settings/` | `accounts/services.py` (`apply_changes`) | `form:credits` | Yes |
| MASS-004 | Variant | `POST /accounts/profile/sync/` | `accounts/services.py` (`sync_profile`) | `json:credits` | Yes |
| MASS-004 | Twin | `POST /accounts/profile/preferences/` | `accounts/services.py` (`apply_preferences`) | `form:credits` | No |

## Notes by ID

- **MASS-001:** Exposes all `Profile` fields via `fields = '__all__'` or `modelform_factory(Profile, exclude=['user'])`, letting callers set `is_moderator`. The twin lists only `['display_name', 'bio', 'website']`.
- **MASS-002:** Uses `fields = '__all__'` on `MembershipSerializer`, or puts `role` in `read_only_fields` while redeclaring `role` on the serializer so the option has no effect. The twin declares `role = serializers.CharField(read_only=True)`.
- **MASS-003:** Unpacks POST data into `Survey.objects.create(**data)` or JSON into a queryset `update(**json.loads(request.body))`. The twin uses cleaned form fields and sets `author=request.user`.
- **MASS-004:** Writes arbitrary keys with `setattr(instance, key, value)` or `profile.__dict__.update(payload)`. The twin iterates over an explicit `EDITABLE` tuple.

See also [Access control](access.md) and [Accounts](accounts.md).

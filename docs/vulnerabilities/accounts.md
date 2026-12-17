# Accounts (`AUTH-001` to `AUTH-003`)

Back to the [vulnerabilities index](../vulnerabilities.md).

This page covers `AUTH-001` through `AUTH-003`. Later account and logging rows are in `tests/catalog.json`. What is still unbuilt is on [Planned examples](not-yet.md).

## Summary

| ID | CWE | Role | Route | File and symbol | Input | Expected finding |
| --- | --- | --- | --- | --- | --- | --- |
| AUTH-001 | CWE-916 | Main | `POST /accounts/passcodes/` | `accounts/passcodes.py` (`store_passcode`) | `form:passcode` | Yes |
| AUTH-001 | CWE-916 | Variant | `POST /accounts/passcodes/kiosk/` | `accounts/passcodes.py` (`store_kiosk_passcode`) | `form:passcode` | Yes |
| AUTH-001 | CWE-916 | Twin | `POST /accounts/passcodes/desk/` | `accounts/passcodes.py` (`store_desk_passcode`) | `form:passcode` | No |
| AUTH-002 | CWE-256 | Main | `POST /accounts/register/` | `accounts/views.py` (`register`) | `form:password` | Yes |
| AUTH-002 | CWE-256 | Variant | `POST /api/users/` | `api/serializers.py` (`UserCreateSerializer`) | `json:password` | Yes |
| AUTH-002 | CWE-256 | Twin | `POST /accounts/join/` | `accounts/views.py` (`join`) | `form:password` | No |
| AUTH-003 | CWE-208 | Main | `POST /accounts/tokens/check/` | `accounts/tokens.py` (`token_matches`) | `source` | Yes |
| AUTH-003 | CWE-208 | Variant | `POST /accounts/tokens/device/` | `accounts/tokens.py` (`digest_matches`) | `source` | Yes |
| AUTH-003 | CWE-208 | Twin | `POST /accounts/tokens/verify/` | `accounts/tokens.py` (`token_verified`) | `source` | No |

## Notes by ID

- **AUTH-001 (CWE-916, weak password hash):** Stores survey passcodes using unsalted MD5 in main and PBKDF2 with a shared salt and 10 iterations in the variant. The twin uses Django's `make_password()`.
- **AUTH-002 (CWE-256, plaintext password):** Saves a user's password directly through model creation or a default `ModelSerializer` without hashing. The twin uses `User.objects.create_user()`.
- **AUTH-003 (CWE-208, timing comparison):** Compares secret tokens with `==` or an early-return character loop. The twin uses Django's `constant_time_compare()`.

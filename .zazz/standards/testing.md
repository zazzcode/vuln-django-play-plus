# Testing

How tests are written and run. Applies to `tests.py` files, `tests/` packages and the proof of every
example. Lab-specific rules are in [vulnerable-lab.md](vulnerable-lab.md) and
[lab-examples.md](lab-examples.md).

## Principles

- Tests are the acceptance evidence. A change in behavior without a test change has no evidence.
- Tests are deterministic: no wall clock without a fixed time, no network beyond servers the test starts,
  no order dependence.
- A test that can only pass on the author's machine is a bug in the test.

## Runner

Django's test runner with `django.test.TestCase` and its client, as `polls/tests.py` uses today:

```bash
python manage.py test                 # all tests
python manage.py test polls           # one app
python manage.py test polls.tests.QuestionModelTests   # one class
```

`coverage` is in `requirements.txt`: `coverage run --source='.' manage.py test`. Do not add pytest or
another runner unless a specification adds it. Later specifications add commands, such as the local
runner of specification 002; use them once they exist.

## Proofs for examples

- Each planned weakness has a test that shows its effect with a harmless marker.
- Each safe twin has a test that sends the same input and shows the effect is absent, and one normal
  request that works.
- A twin is tested only by an input that reaches its protection. If the twin reads a field the input
  lacks, a rejected request proves nothing: send an input that carries every field, then break the twin
  locally and confirm the test fails.
- Prefer one table of cases shared by the weakness and its twin over many near-identical tests.
- Tests may name example IDs, as [lab-examples.md](lab-examples.md#ids) allows. That makes them answer
  material: they are listed in [answer-material.md](answer-material.md) and never given to a scanner.

## Value over volume

Flag and avoid tests that only check a mock was called, duplicate a stronger nearby test, inspect source
text instead of behavior, or use inputs that real requests cannot send.

## Evidence on a pull request

- The exact commands and their results.
- For a key change, the key check result.
- No skipped test left behind and no test disabled to make a change land.

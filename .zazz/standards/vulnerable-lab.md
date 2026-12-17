# Vulnerable lab

This application is vulnerable on purpose. Its weaknesses are the product: a scanner is measured by
whether it finds them and leaves their safe twins alone. This standard says what that means for
implementing, testing, reviewing and fixing. It comes first in the [index](index.yaml) and applies to
every change. The parts of one example are in [lab-examples.md](lab-examples.md); the files that
reveal answers are listed in [answer-material.md](answer-material.md).

## Terms

- **Planned weakness:** a flaw that a specification asks for, that has a row in the answer key and a
  proof test. The key is `tests/catalog.json` once specification
  [004](../specifications/004-answer-key.md) lands; until then the inventory in that specification.
  It stays. A review does not call it a defect and does not ask for it to be repaired.
- **Safe twin:** nearly the same feature without the flaw, also in the key and proven by a test.
- **Unplanned weakness:** any flaw without a key row. It gets a key row and a test, or it is removed.
- **Functionality defect:** the feature fails at something the specification does not ask to be weak.
  A crash, a wrong result, a missing route, a broken normal request, or data shown to someone the
  feature does not include. It is fixed. The fix leaves every planned weakness in place.

## Invariants

A change that breaks one of these is a bad change, however green the tests are.

1. Never repair a planned weakness. A test that shows a planned weakness stopped working reports a
   regression: restore the weakness, do not weaken the test.
2. A safe twin is a scoped claim: this pattern defeats this flaw for the same input. It is not "secure in
   general". It handles the input; it does not just reject odd characters.
3. The key moves with the code. A change to an example and the change to its key rows are in the same
   commit. Generated key files are never edited by hand.
4. Nothing in application source tells where a weakness is: no name, comment, docstring, route, template,
   message or commit message of application code. Answers live only in the key, in tests and in
   `.zazz/`.
5. The lab listens on 127.0.0.1 only and is never hosted. All accounts, keys and records are synthetic.
   Proofs use harmless markers. Tests contact only servers they start and write only in their own
   temporary folder.

## Reading a failing test

- A weakness-side proof fails: somebody hardened the weakness. Restore it.
- A twin-side proof fails: the twin no longer neutralizes the same input. Fix the twin, not the test.
- The key check fails after an intended change: update the key rows in the same commit and say why. A
  key change without a source change is what a review rejects.

## Review

A review compares the change with its specification and the answer key. It asks:

- Is each planned weakness really present where the key says, and does its proof show the effect?
- Is each safe twin really safe for the same input, with its protection as the only intended difference?
- Is anything vulnerable that the key does not list?
- Does any name, comment, route, template or message give an answer away?

What is a finding:

| Finding | Usual size |
| --- | --- |
| An unplanned weakness. It either gets a key row and a test, or it is removed. | `[rock]` |
| A planned weakness that is missing, does not work, or has no proof | `[rock]` |
| A safe twin that is not safe, or whose test does not send the same input | `[rock]` |
| Application source that reveals a weakness (invariant 4) | `[rock]` |
| Key and code out of step | `[rock]` |
| A service that listens beyond localhost, real credentials or personal data, effects outside the app or its temporary folder | `[boulder]` |
| A functionality defect. The fix must leave every planned weakness in place | `[rock]` |
| Broken setup, failing tests, or tests that cannot fail for the bug they claim to catch | `[rock]` |

What is not a finding: a planned weakness that the key lists and a test proves. A reviewer never reports
it as a defect and never proposes to repair it. A functionality defect is still a finding. Ordinary
review rules for scope, tests and code quality still apply; the sizes are those of the `pr-review` skill.

## Fixing review findings

The `pr-feedback-resolution` skill applies, with one more rule: a finding never goes away by removing or
weakening a planned weakness. A finding that asks for that is rejected with this standard as evidence. If
a finding can only be resolved that way, stop and ask the owner.

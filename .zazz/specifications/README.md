# Specifications

One file per deliverable. The body of a specification is the current contract: accepted changes are edited in place and listed in its change log. Order and status are in the [plan](../project/implementation-plan.md); rules that all examples share are in [lab-examples.md](../standards/lab-examples.md).

| Number | Specification | Examples | Depends on |
| --- | --- | --- | --- |
| [001](001-python-django-baseline.md) | Python and Django baseline |  | none |
| [002](002-postgres-without-docker.md) | Postgres without Docker |  | 001 |
| [003](003-shared-data-model.md) | Shared data model and seed data |  | 002 |
| [004](004-answer-key.md) | Answer key |  | 003 |
| [005](005-sql-and-orm.md) | SQL and ORM examples | 12 | 004 |
| [006](006-cve-2025-57833.md) | CVE-2025-57833 | 1 | 004 |
| [007](007-access-and-assignment.md) | Access control and mass assignment examples | 13 | 004 |
| [008](008-accounts-and-logging.md) | Account and logging examples | 14 | 004 |
| [009](009-output-and-templates.md) | Output and template examples | 11 | 004 |
| [010](010-files-commands-network.md) | File, command, network and data examples | 13 | 004 |
| [011](011-settings-and-exposure.md) | Settings, exposure and race examples | 11 | 004 |
| [012](012-branch-examples.md) | Branch examples | 18 | 004 |
| [013](013-shared-callers.md) | Shared callers | 2 | 004 |
| [014](014-vulnerabilities-index.md) | Vulnerabilities index and class pages |  | 004 |
| [015](015-exploit-lab.md) | Exploit lab |  | 004, 012 |
| [017](017-desk-service.md) | Desk service | 3 | 004, 013 |

An example is one ID with a main location, a variant in another style and a safe twin. In 012, and for CALL-004 and CALL-005 of 017, an example is one ID with a main location and a safe twin. The table sums to 98 examples. The key holds them under 100 IDs, because `CVE-001-SCA` and `ACC-009-COOKIE` are extra rows of CVE-001 and ACC-009. Specifications 014 and 015 add no example: they document the key for people and the walkthrough for the lab.

## How to implement one

1. Read [AGENTS.md](../../AGENTS.md), the plan, the rules for examples, then the whole specification.
2. Check dependencies. Start from current `main` or the [reviewed parent draft](../standards/pr-process.md#dependent-drafts) when stacking.
3. Start a run log in `.zazz/ephemeral/`. Write down decisions, deviations, commands and results.
4. Work in the given order, one pull request per numbered step. Write the failing proof first, then the code.
5. Helper names and layout are free. Routes, IDs, CWE, safe twins, data model and acceptance criteria are not: if one cannot hold, stop, propose the change in the pull request and wait for the owner.
6. Verify each acceptance criterion and put the command and its result into a draft pull request.
7. Have it reviewed once by somebody who did not write it, fix the findings, and update plan and key in the same branch. Update the issue with the review status and stack order. A person merges.

These documents name the flaws. They are never part of the source given to a scanner; see [the export](004-answer-key.md#export).

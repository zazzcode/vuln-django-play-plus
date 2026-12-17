# Planned examples (not in the catalogue yet)

Back to the [vulnerabilities index](../vulnerabilities.md).

These groups are specified, but they are not built and are not in `tests/catalog.json` yet. Accounts after `AUTH-003`, output and templates, and the first library step are already in the catalogue. This index has a written page for `AUTH-001` through `AUTH-003` only. The later rows are scored from `tests/catalog.json`.

- **Rest of specification 010 (Files, commands, network, and data):** File paths and uploads, outgoing requests, redirects, and imports. `CMD-001`, `CMD-002`, and `CODE-001` are already in the catalogue.
- **Specification 011 (Settings, exposure, and race):** Cookie attributes, deployment settings, cross-origin rules, embedded keys, information exposure, and race conditions.
- **Specification 012 (Branch examples):** Control-flow examples where a request value selects a branch and data takes different paths, including `match` statements, `if`/`elif`/`else`, and a value stored in a dictionary then used. Routes do not need a UI link.
- **Planned shared-caller work:** Several API routes call one function or method, one route does not call it, and a safe twin shares the routes and calls a function without the flaw. Sharing alone is not the weakness.

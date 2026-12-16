# Rules for examples

These rules apply to every example in the specifications.

## Parts

Each example has an ID and these parts:

- **Main location:** a feature that a real survey app could have, with the flaw.
- **Variant:** the same class in another style, often spread over modules, classes or framework hooks.
- **Safe twin:** nearly the same feature without the flaw. It accepts the same kind of input and handles it; it does not just reject odd characters.
- **Proof:** tests that show the effect on the first two and its absence on the twin.
- **Key rows:** entries in `tests/catalog.json`.

## Code

- Use neutral names for files, functions, routes, templates, messages and commits that touch application code. No comment, docstring or name may say that something is wrong or right.
- Write code a competent developer would write in a hurry. No dead code, no flaw without a feature around it.
- One flaw per location. If a second one is unavoidable, give it its own row.
- The twin's protection must be the real reason that it is safe, and the only intended difference.
- Templates for pages without an output example use autoescape. Forms have a CSRF token unless the example is about that.

## Safety

- The lab listens on 127.0.0.1 and is not for public hosting.
- All accounts, keys and records are synthetic.
- Proof inputs use harmless markers: arithmetic, a fixed word, a marker file in a temporary folder, or a script that sets one variable.
- Tests contact only servers that they start themselves, and write only in their own temporary folder.
- Describe the effect in documents; do not copy published exploit code.

## Do not repair

A main location or variant that stops working is a regression. Restore it; do not weaken the test. Do not change an example that exists, the original app's included, without saying so in the pull request. Do not raise the pinned Django version to silence an audit.

## IDs

`<GROUP>-<number>`, permanent once merged. Groups: `ORIG`, `SQL`, `ORM`, `CVE`, `ACC`, `MASS`, `AUTH`, `LOG`, `HTML`, `TPL`, `OUT`, `CMD`, `CODE`, `FILE`, `NET`, `NAV`, `DATA`, `TEXT`, `CONF`, `INFO`, `RACE`, `CALL`. IDs appear in the specifications, the key and tests, never in application source.

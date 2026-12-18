# Examples

The lab walkthrough: one section per example ID. Each section gives the route and the
code location, why the example is here, and how its proof shows the effect. The
specifications under `.zazz/` are the contract and `tests/catalog.json` is the
machine-readable answer key; this page is the human one. An example is added here in
the same commit as its code, tests and key rows.

Proof inputs are harmless markers: a synthetic balance, a fixed word, an arithmetic
expression, a marker file in a temporary folder. No published exploit code is copied
here.

## RACE-001 Spend a credit (CWE-362)

**Route and code.** `POST /integrations/credits/spend/` runs `spend_credit` in
`integrations/credits.py`; `POST /integrations/credits/claim/` runs `claim_bonus` in
the same module; the safe twin `POST /integrations/credits/use/` runs `use_credit`.
The balance is the `credits` field of `accounts.Profile`, and `CreditClaim` records a
bonus claim.

**Why.** CWE-362, a race between two requests. The main location reads `credits`,
subtracts in Python and saves, so two requests that arrive together both read the same
balance and both believe they spent it. The variant checks `exists()` and then creates
the claim row, with no constraint that could refuse the second row. Specification 011
asks for a class where the same credit can be spent twice.

**How.** The proof signs in as `ada`, gives her profile one credit, and sends the same
POST twice at the same time from two threads.

- Main: both requests answer `spent: true`, and the balance falls by one, so one
  credit buys two spends.
- Variant: both requests answer `claimed: true`, and two claim rows exist for the
  same member and day, so one daily bonus is granted twice.
- Twin: the conditional update spends once. One request answers `spent: true`, the
  other answers `409` with `spent: false`, and the balance falls by one.

Proof: [tests/test_race.py](../tests/test_race.py). Postgres only: SQLite serializes
writers, so a second request cannot reach the window, and the test skips there.

**References.**
[CWE-362](https://cwe.mitre.org/data/definitions/362.html),
[PortSwigger: race conditions](https://portswigger.net/web-security/race-conditions).

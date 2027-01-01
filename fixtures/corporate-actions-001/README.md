# Corporate actions 001 — validation reference (v1)

## Why this exists

A historical backtest can look profitable because its dataset loses bankrupt
companies, handles acquisitions incorrectly or joins unrelated securities
through a recycled ticker. This fixture turns those risks into reproducible
checks before strategy research proceeds.

The four-case idea and point-in-time/coverage checks were proposed in
[research issue #1](https://github.com/ambassadorofaloha/agentic-trading-research-commons/issues/1#issuecomment-8257733267).
The contributor disclosed an affiliation with a market-data vendor. This is an
independent synthetic reference, not an endorsement or validation of any vendor.

## Run

From the repository root, with Python 3.10+ and no external dependencies:

```sh
python -m unittest discover -s tests -v
```

The input and hand-calculated checkpoints are in [cases.json](cases.json).
The reference [implementation](../../validation/corporate_actions.py) uses
integer cents and integer shares. Run the reference against the expected
checkpoints, or independently implement a reader/simulator and compare every
checkpoint rather than only the combined total.

| Fixture | Opening | Settlement | Final equity |
|---|---:|---|---:|
| Cash acquisition | 10 × $100 = $1,000 | $110 cash/share | $1,100 |
| Stock acquisition | 10 × $50 = $500 | 2 replacement shares per target share; new price $26 | $520 |
| Bankruptcy | 10 × $25 = $250 | Explicit zero final shareholder recovery | $0 |
| Ticker reuse | 10 × $30 = $300 | $20 cash/share; different ID later has same ticker at $50 | $200 |

The four independent portfolios total $2,050 at opening and $1,820 at close.
They are invented examples, not a return series or investment recommendation.
All cash is treated as settled immediately at the effective event, with zero
taxes, fees and transaction costs. Replacements and exits are not orders.

## Additional validation gates

- Mark only by permanent security ID. The same ticker is not the same security.
- A retired security cannot continue carrying stale prices or accept new marks.
- Missing recovery is not zero. An actual bankruptcy often involves uncertain,
  delayed or nonzero recovery, and a delisting alone is not bankruptcy.
- Explicit replacement terms are required; reject unsupported fractional shares
  rather than inventing cash in lieu.
- A conflicting event or repeated event ID fails closed.
- Fundamental values are visible only from their publication/filing timestamp;
  before a revision, retain the earlier value. A missing availability date is
  not a usable point-in-time observation.
- Compare each dataset's year/exchange inventory to an independently declared
  reference universe, including inactive securities. Report missing and extra
  identifiers, status conflicts and both denominators. No reference universe
  means coverage is unknown, not 100%.

## Next stage: real-data certification

No market dataset is included. For each of the four real-world analogues,
contributors should supply a publicly shareable source citation, permanent
identifier mapping, effective date, official consideration/recovery terms,
raw price provenance and a checkable derived outcome. Verify licenses before
making any data public. A dataset must pass both synthetic and real-world
checks before being used in a historical strategy comparison. Document missing
or corrected records rather than silently filling them.

## Limitations

This narrow reference does not support mixed cash/stock mergers, partial
tenders, split events, spin-offs, rights issues, delayed bankruptcy payouts,
fractional share settlements, bonds, leveraged positions, transaction fees or
taxes. It assumes ordered effective events and exact, complete marks at each
checkpoint. Coverage inventory is not price completeness. The reference is not
a production accounting or execution engine, and passing it proves neither
market-data completeness nor strategy profitability.

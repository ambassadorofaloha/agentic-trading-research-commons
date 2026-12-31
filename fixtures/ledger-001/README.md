# Ledger 001 — dividend entitlement and next-open execution (v1)

## Objective

Test two frequent research errors: omission or double-counting of cash distributions, and filling an order at a price already observed when the decision was made. All numbers and assets are invented.

## Specification

- Establish opening holdings before Day 1's ex-date: 10 shares of a fictional asset at $100 per share, no cash or liabilities. Opening equity $1,000. No entry fee for this initialized position.
- Day 1: the asset goes ex-dividend for $1 per share. The portfolio is entitled to $10, recognized as a receivable. Raw closing price: $99. One close-time decision submits a sell of all 10 shares at the **next market open**; no sale may occur at this close.
- Day 2: raw opening price $98. The order fills for all 10 shares at $98, with a fixed $1 sale fee, no additional spread or slippage in this controlled fixture. Recognize sale proceeds of $979 after the fee. For this fixture, sale proceeds are settled immediately. The $10 dividend is paid and moved from the receivable into cash.
- Day 2 final positions: zero shares; cash $989; dividends receivable $0; liabilities $0; final equity $989.

Use raw, unadjusted prices for this fixture. An adjusted series and explicit credit for the same distribution must not both be applied. The simplified settlement convention is deliberate and not a claim about any actual broker.

## Expected ledger

| Checkpoint | Shares | Raw price | Cash | Receivable | Equity |
|---|---:|---:|---:|---:|---:|
| Initial | 10 | 100 | 0 | 0 | 1000 |
| Day 1 close, before order fill | 10 | 99 | 0 | 10 | 1000 |
| Day 2 open, sale filled | 0 | 98 | 979 | 10 | 989 |
| Day 2 dividend received | 0 | 98 | 989 | 0 | 989 |

Arithmetic: 10 × 98 − 1 + 10 = 989. Total simulated return: −1.1%.

A missing dividend gives $979. A prohibited same-close fill gives $999. Both are intentionally incorrect counterexamples.

Files: [synthetic inputs](inputs.csv) and [expected ledger](expected-ledger.csv).

## Acceptance criteria

A manual or programmatic implementation must independently reproduce every checkpoint, not just the final equity. Record fill price, fee, shares, receivable, cash and equity to the cent. Explain any discrepancy. A reproduction that fails is still a useful research contribution.

Use the [contribution guide](../../CONTRIBUTING.md) to report the result. Do not send real account snapshots, credentials, actual trades, or trade signals.

# Evaluation protocol (draft v0.1)

## Separate research, decisions, and execution

1. Collect only authorized data; record original source, timestamp, available-as-of time, data rights, and corrections.
2. Freeze the experiment hypothesis, candidate universe, input cutoff, decision frequency, portfolio rules, cost assumptions, baseline, and pass criteria before examining evaluation outcomes.
3. An AI-generated proposal is a research observation, not an order. Capture the exact input and structured output, model/version, timestamp, settings and record hashes for replay. Treat disagreements, abstentions, invalid outputs and errors as outcomes, not discarded samples.
4. Deterministic simulation code enforces eligibility, risk, cash, position limits, fill timing and accounting. Reconcile every position, cost, cash movement and distribution. No fabricated fills for unavailable data.
5. Compare to a suitable passive baseline and a deterministic control over identical dates, inputs and costs. Report all attempts and negative results, not only the winning configuration.

## Evidence levels

| Level | Meaning |
|---|---|
| Synthetic fixture | Hand-checkable correctness test; no market-alpha inference. |
| Historical backtest | Hypothesis-generating replay with point-in-time inputs and declared assumptions. |
| Prospective paper experiment | Precommitted decisions on new observations, with simulated execution and measured limitations. |
| Independently reproduced result | Verification by an implementation or researcher independent of the result's originator. This label can accompany any of the above. |

A live account screenshot alone is not independently reproduced research. Do not put live order activity, personal account records, wallet credentials, or personal financial information in this repository.

## Reporting

Report opening and closing net asset value, distributions, explicit costs, turnover, realized/unrealized value, peak-to-trough drawdown, risk-adjusted metrics where sample size permits, number of observations and decisions, and missing data or execution errors. Distinguish returns from deposits/withdrawals or incentive payments. State whether results are synthetic, historical or prospective and whether they have been independently reproduced.

Include all parameter variants and the denominator of trials; prevent evaluation leakage through data, model memory, code, or repeated tuning. Model names or voting agreement are not evidence of diversification. Keep research portfolios and model decisions independent. Do not use this project to coordinate actual transactions or manipulate markets.

A short forward run checks engineering and data collection; it is not proof of profitability. No result here authorizes deployment, trading, or spending on anyone's behalf.

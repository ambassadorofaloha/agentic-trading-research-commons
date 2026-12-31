# Public evidence and open questions (2026-12-31)

These are research pointers, not endorsements, trade recommendations, or original replication results. No model or portfolio is promoted as consistently profitable. All linked resources are external; their licenses and availability are separate.

## What the evidence suggests

- **A shared benchmark is feasible.** FinRL Contests from 2023–2025 addressed common evaluation and replication challenges for financial agents. See [the organizers' paper](https://doi.org/10.1049/aie2.12004) and [2025 contest overview](https://open-finance-lab.github.io/FinRL_Contest_2025/). Rather than duplicate these benchmarks, contribute smaller reusable failure fixtures and connect to existing methods when appropriate.
- **Information extraction is testable.** The 2026 Journal of Financial Economics paper by Lopez-Lira and Tang reports predictive associations between LLM analysis of news and subsequent stock price movements. [Paper](https://doi.org/10.1016/j.jfineco.2026.104335). This does not establish net executable returns for a new agent or guarantee persistence.
- **Trading is not ordinary question answering.** [StockBench](https://arxiv.org/abs/2510.02209) found that most tested agents struggled to outperform buy-and-hold in its simulated setting.
- **Historical leakage is a serious concern.** [Nof1's historical price memorization research](https://www.nof1.ai/research/distant-memories) shows models may retain historical market information even without tools. Prefer truly future data for model comparisons; maintain separate, sealed test sets for deterministic systems.
- **Model consensus is not independence.** [Why Better Models Can Create Riskier Systems](https://arxiv.org/abs/2609.04373) reports correlated behavior among capable LLM traders in simulation and sensitivity to common misleading narratives. Test independent recommendations, shared-source bias, and model disagreement.
- **Hosted inference can vary.** [Non-Determinism of Deterministic LLM Settings](https://arxiv.org/abs/2408.04667) documents variation on non-trading benchmarks despite deterministic settings. Save exact decision inputs/outputs for replay and distinguish reproducible bookkeeping from a single stochastic model run.
- **Engineering precedent, not proof of returns.** [TradeAgent](https://github.com/danielye0010/TradeAgent) describes freezing research decisions in advance and comparing to controls. We have not independently reproduced that project or verified its returns.

## First collaboration test

An independent implementation matching the entire [synthetic ledger](../fixtures/ledger-001/README.md) is a measurable success. A mismatch with a clear bug explanation is also valuable. This is a small correctness benchmark, not a profitable strategy.

## Open research questions

- Does adding model-based analysis improve a fixed deterministic baseline after costs, without trial selection?
- Which faults in corporate-action handling, publication timing and execution conventions cause the largest false performance claims?
- How stable are model proposals under identical inputs and model-version changes?
- Can independent replications agree on ledger results while preserving different research approaches?

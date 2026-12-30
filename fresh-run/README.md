# Mind2Act World · Fresh Run

Independent review snapshot for [Harbor PR #95](https://github.com/harbor-index/adapters/pull/95), following the [review](https://github.com/harbor-index/adapters/pull/95#pullrequestreview-6540573118) and [public preregistration](https://github.com/harbor-index/adapters/pull/95#issuecomment-8186356534). The PR branch and official evidence repositories are unchanged. This is the new comparison only.

**[Download the full review package](https://github.com/walawalagoose/adapters/raw/refs/heads/mind2act-fresh-run-review-20261230/fresh-run/mind2act-fresh-run.zip)** · [Candidate README](./ADAPTER.md) · [Parity JSON](./parity_experiment.json) · [Code inventory](./code-inventory.csv)

| Study | Standalone | Harbor | Harbor − standalone | Observed ranges |
| --- | ---: | ---: | ---: | --- |
| Initial 30 sessions | 48.96433 ± 6.97368 | 44.04513 ± 9.25658 | −4.91920 | 40.00–62.70 and 27.94–60.00 |
| Primary after the paired repeat | 48.96433 ± 6.97368 | 50.71179 ± 4.76765 | +1.74746 | 40.00–62.70 and 44.20–60.00 |

**[Preregistered comparison](https://github.com/harbor-index/adapters/pull/95#issuecomment-8186356534).** All initial pairs started after 11 a.m. PST on December 29, 2026. We ran one pair at a time in three rounds. The first pass yielded 48.96433 ± 6.97368 standalone and 44.04513 ± 9.25658 on Harbor. One standalone model request timed out on E2/easy in round 1. After completing all 15 initial pairs, we repeated that pair once. Both repeat scores (0 and 100) replace the initial scores (0 and 0). The standalone repeat had three HTTP 500 responses. No other pair was repeated.

| Round | Standalone | Harbor |
| ---: | ---: | ---: |
| 1 | 40.00000 | 47.93538 |
| 2 | 62.70000 | 60.00000 |
| 3 | 44.19298 | 44.20000 |

Each round weights the five official task scores equally. We report the mean and sample SEM over three round means. The observed ranges overlap from 44.20 to 60.00. Harbor averaged 1.74746 points higher overall. The gap varies by task, including +65.67 for DR2/hard and −33.33 for E2/easy. The robot executed at least one control step in 14/15 standalone and 15/15 Harbor sessions in the primary comparison.

**Execution.** Both sides used Claude Code 2.1.332, the same 2077 endpoint, adaptive thinking with high effort, 8,192 maximum output tokens, 150 turns and 1,800 seconds. All 32 scored sessions returned `deepseek-v4-1-flash-261214`. In round 2 the standalone DR2/hard launch failed before a model request or valid outcome. The allowed retry started 997.7 seconds after its Harbor counterpart. The initial launches were paired. This timing difference limits the comparison for this pair.

**Earlier evidence.** The earlier six-run comparison scored 20.80 standalone and 18.00 on Harbor. The December 24 continuous study (2.45 vs 2.25) is supporting evidence. The retrospective grouped study is exploratory. None of these scores enter the fresh run.


## Inspect the records

[32 sessions](./sessions.csv) · [15 pair decisions](./decisions.csv) · [Per-case scores](./cases.csv) · [All launches](./launches.json) · [1,912 request measurements](./requests.csv) · [Round summaries](./by-round.json) · [Registration](./registration.json)

Slot IDs starting with 4 indicate the repeat of round 1. The two DR2 tasks use upstream IDs starting with FR2. All timestamps are UTC or Unix seconds. A request status of 0 means that the gateway received no HTTP status. There were 1,884 HTTP 200 responses, three HTTP 500s and 25 requests without a status. The one request logged as TimeoutError determined the repeat. Median successful task response times for the primary sample were 20.12 s standalone and 19.00 s Harbor.

## Verify offline

Extract the ZIP and run `python -B verify.py` with Python 3.11 or newer. No inference or GPU is needed. The archive includes the full candidate adapter, the 39cf07d reference protocol and selection, all scored simulator outcomes, Harbor verifier receipts and task checksums. The original PROTOCOL.md describes the base setup. The public comment in registration.json fixes the fresh-run cutoff and paired repeat rule. The comparison candidate changes only README.md, parity_experiment.json and the Harbor version in sources.lock.json relative to 260a0f6.

The scheduler encountered a path error reading the budget file after the last pair finished. We checked for pending requests and ran the unchanged reporting script offline on the saved outcomes. No additional trials were launched. The package orders each case's scores by round. Trial receipts contain selected fields. No prompts from model sessions, model replies, images, credentials or host paths are included in the logs.

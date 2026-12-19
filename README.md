[Sebastian Guo](https://github.com/SebGuo) &nbsp; / &nbsp; **A01** &nbsp; / &nbsp; Applied AI &nbsp; / &nbsp; [Case study](https://sebguo.github.io/cases/a01/) · [Portfolio](https://sebguo.github.io/)

# Financial Sentiment & Customer Intelligence

**UPF team study of financial news and an independent customer feedback simulation**

The team benchmark compares five models, including two large language models (LLMs). The separate monitoring example uses synthetic posts. Both analyses belong to A01.

**[Live dashboard ↗](https://sebguo.github.io/ai-financial-sentiment-analytics/)** · [All UPF cases](https://sebguo.github.io/upf-business-analytics/) · [Review queue](results/queue.csv) · [Model scores](historical.csv) · [SQL analysis](sql/monitor.sql)

Which complaints should the operations team investigate first? How should a team choose a sentiment model for financial news?

**UPF-BSM · Applied AI** · 480 synthetic posts · 2 fictional platforms · 5 historical model scores · Python and SQL

![Financial sentiment and customer feedback](preview.png)

## Executive summary

| Decision | Evidence | Recommended action |
|---|---|---|
| Which complaints need attention today? | Negative withdrawal posts rose from 20% to 70% at Atlas Demo. The comparison platform stayed at 20%. | Check for duplicate reports and compare timestamps with withdrawal logs before escalating. |
| Which models merit a second test? | The embedding and financial classifiers scored 0.6932 and 0.6855 on macro F1, ahead of the two LLMs in the historical results. | Retest the two leaders on identical held-out posts. Compare error types and latency before selecting a model. |

**Two sources, two decisions.** The operations demo uses 480 synthetic posts with predefined labels. The five model scores come from a UPF group assignment. Neither optional TinyLlama inference path has been validated here.

## How the analysis works

A customer can be bearish about a token and still praise the platform’s support. The review queue measures service complaints. The model comparison measures sentiment about financial markets. Each task needs its own labels and evaluation.

| Business question | Method | Evidence |
|---|---|---|
| Is a complaint spike specific to one brand? | Python prepares feedback and SQL groups posts by topic and brand | [Brand comparison](results/signals.csv) |
| What should operations investigate first? | SQL window functions flag changes against the prior week | [Review queue](results/queue.csv) |
| Does a generative AI model improve classification? | Compare reported macro F1 across five approaches | [LLM benchmark](scores.svg) · [Ranking SQL](sql/benchmark.sql) |

## Social listening and brand monitoring
### Turning community feedback into a review queue

In UK community operations I worked on social listening, customer surveys and support guidance. The survey covered notification channels, support needs, barriers to inviting friends and preferred activities. This influenced the questions in this case. All posts in the monitoring demo are simulated. The university benchmark is a separate exercise.

| Signal | First check | Owner and follow-up |
|---|---|---|
| Repeated reports of an inaccessible campaign page | Group duplicates by route, time and device. Reproduce the failure on a clean session. | Product Operations tests the fix and updates the [access guide](https://github.com/SebGuo/global-app-distribution-operations). |
| Frustration about referral credit | Compare wording, attribution and payout status before inferring sentiment or abuse. | Campaign Operations reconciles the [claim](https://github.com/SebGuo/exchange-growth-analytics/blob/main/referral_review.sql) and clarifies the rule. |
| A survey preference for one channel | Keep stated preferences separate from observed delivery and response. | The lifecycle team designs a [holdout test](https://github.com/SebGuo/customer-reactivation-analytics) before moving budget. |

This routing table is a proposed manual review step. The SQL demo measures complaint shares and does not perform device diagnosis or identify individual customers.

### Withdrawal complaints and escalation criteria

**Review Atlas Demo first.** Negative withdrawal feedback rose from 20% to 70% (+50 percentage points). Birch Demo stayed at 20%, and Atlas fees and support showed no increase.

![Synthetic feedback dashboard](results/dashboard.svg)

The alert covers 7 of 10 posts today versus 14 of 70 last week. Check for duplicate reports and compare complaint times with withdrawal logs before escalating. These figures measure the share of posts, not the share of failed transactions.

[Review queue](results/queue.csv) · [Daily metrics](results/signals.csv) · [SQL logic](sql/monitor.sql) · [Python pipeline](monitor.py)

### Early warning rule and trade-offs

Python creates 480 synthetic, pre-labelled posts across two fictional platforms, three topics and eight days. SQLite calculates a pooled seven-day baseline per platform and topic, excluding today. The illustrative rule requires seven observed days, 70 prior posts, 10 current posts, five negative posts today and a rise of at least 20 percentage points. Missing days suppress alerts. The review queue shows the latest day. The feedback chart covers all eight days. Repeated templates test SQL logic and cannot measure model quality.

Lower thresholds would catch smaller spikes and increase the review workload. To calibrate the rule, compare confirmed incidents caught and messages reviewed per day across several thresholds.

## Market intelligence and LLM evaluation

The UPF team classified English financial posts as bearish, bullish or neutral. The labels describe the outlook expressed in the post. They do not predict returns.

### Model selection and validation plan

The embedding classifier led the financial classifier by just 0.0077 macro F1. Treat them as candidates for a paired retest. TinyLlama trailed the leader by 0.1095. Qwen and TinyLlama used different prompts and models, so the gap cannot isolate the effect of examples.

![Historical macro F1](scores.svg)

[Historical scores](historical.csv) · [Python inference](run.py) · [SQL evaluation](sql/evaluate.sql)

## Technical implementation and reproducibility
### Offline demo and tests
Run from the repository root with Python 3.12. No credentials or downloads required.

~~~sh
python monitor.py
python run.py
python -m unittest -v
python dashboard.py
~~~

### Optional TinyLlama inference

Install the model dependencies in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
```

#### Customer feedback classification
Run `python monitor.py --classify sample.csv`. The three fictional examples only exercise the interface. Use unique IDs, ISO dates and anonymized messages. TinyLlama is prompted for topic and tone. Python validates JSON, routes invalid replies to local_output/invalid.csv and excludes them from rates. Check invalid counts before interpreting results. Local exports include message text. No live feed is connected. This inference path has not been run here.

#### Zero-shot market sentiment classification

```sh
python run.py --infer
```

This downloads [financial tweets](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment) and [TinyLlama](https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0) for CPU inference. Verify dataset label IDs (0 bearish, 1 bullish, 2 neutral) before interpreting results. The new pilot takes 10 per class from shuffled validation data. It overwrites predictions.csv with shuffled positions and labels only. SQLite computes accuracy, macro F1 and confusion counts. Invalid replies count as errors. Macro F1 averages the three class F1 scores equally.

## Data sources and limitations
Based on a UPF Barcelona School of Management group assignment by Vanshika, Sebastian and Alban. historical.csv transcribes a saved June 9, 2026 presentation summary. The final notebook and original predictions were unavailable for verification. The Python and SQL here are a new implementation. The optional pilot has not been run and does not recreate the five original experiments.

Before deployment, compare models on the same held-out items with natural class frequencies. Review bullish-to-bearish reversals separately, inspect ambiguous posts and measure CPU latency. No original posts, private links or teammates' code are distributed.

GitHub language statistics exclude the dashboard template and generated HTML. The [template](view.html) and [Python build](dashboard.py) are available for inspection.

---

Personal portfolio by Sebastian Guo · MSc in Management, Business Analytics · UPF Barcelona School of Management. The school mark identifies the academic context. This is an independent presentation of the work.

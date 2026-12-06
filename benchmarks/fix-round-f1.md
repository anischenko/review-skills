# Fix round F1: results

Date 2026-12-03. Skills at `10fba89`: the F1 edits from c20eeae plus the .NET notes added later (not measured on their own). The 15 reports of the first F1 attempt were lost with a cleared scratchpad, so this is a re-run.

## What was run

- **Problem cases:** the four where a79f1eb lost to v0.1.0 or rated one level too high, with 2 runs each: `perf-blazor-statehaschanged`, `logic-linq-deferred`, `perf-job-n-plus-one`, `test-disabled-only`.
- **Guard cases:** 1 run each. They check that the stricter disproof rule does not argue real defects away: `logic-culture-datetime`, `perf-httpclient-memory`, `test-good`, `sec-raw-html`.
- **Compared against:** the existing single runs of v0.1.0 and a79f1eb from the full run (`full-run-a79f1eb.md`).
- **Grading:** `tools/grade.py` against the answer keys. The 14 findings outside the keys went to two judges (Opus, Sonnet) under `tools/judge-brief.md`, merged by `tools/panel.py`. The judges agreed on all 14 (kappa 1.0). Their verdicts are added to `adjudications/<case>.json`.
- **Not re-run:** `orch-full-project-rules` (a full review is 6 agents) and the extra v0.1.0 runs. Both are moved to plan item 15.

## Results (`tools/compare.py`, means per case, 95% interval clustered by case)

| Metric | v0.1.0 | a79f1eb | F1 | F1 − a79f1eb | F1 − v0.1.0 |
|---|---|---|---|---|---|
| Recall | 100% | 93% | **100%** | +7 pp (noise) | 0 |
| In-key hits per case | 1.75 | 1.50 | 1.69 | +0.19 (noise) | −0.06 (noise) |
| Valid outside key | 1.25 | 0.50 | 0.88 | +0.38 (noise) | −0.38 (noise) |
| Noise per case | 0.88 | 0.12 | **0.06** | −0.06 (noise) | **−0.81 (better)** |
| Important+ noise | 0 | 0 | 0 | 0 | 0 |
| Trap hits per case | 0.25 | 0.12 | 0.06 | −0.06 (noise) | −0.19 (noise) |
| Verdict right | 100% | 100% | 100% | 0 | 0 |

Stability: of the keyed findings F1 found in any run, 13 of 13 were found in both runs.

### The losses F1 targeted

| Loss in a79f1eb | F1 result |
|---|---|
| `perf-blazor-statehaschanged`: the Virtualize finding argued away (recall 1/2) | **Fixed:** 2/2 in both runs |
| `logic-linq-deferred`: one finding one level too high | **Not fixed:** one level too high in both runs |
| `perf-job-n-plus-one`: one level too high | Half fixed: run 1 one level too high, run 2 exact |
| `test-disabled-only`: one level too high | **Not fixed:** one level too high in both runs |

Severity in v0.1.0 was exact in all four. The over-rating that came with a79f1eb is still there in 5 of 6 F1 runs. One F1 run of `perf-blazor` rated a finding one level too low.

### Guards

All four guard cases keep 100% recall with no noise. The disproof rule did not argue any keyed defect away. `logic-culture-datetime` added two real findings outside the key: two separate "now" readings, and an empty tax field that aborts the import.

## Reading

- The disproof wording fixed the one recall loss, and noise stayed at the a79f1eb level, well below v0.1.0.
- The severity over-rating is not fixed by F1. It needs its own change: the severity rule in the reviewer templates, measured on these three cases.
- The differences against a79f1eb are within noise: 8 cases with 1–2 runs each only show large shifts.
- **Adjudication conflict:** the old single-adjudicator file judged "repeated status values return duplicate orders" (`logic-linq-deferred`) false, while this panel judged two similar findings real. Both are now in the file; the next grading of that case should settle it with a third judge.

## Cost

12 reviewer runs, 79k–98k subagent tokens each (~1.05M in total), plus 2 judges (~0.21M).

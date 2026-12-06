# Decisions

Why the skills look the way they do, how they were tested, and what each
decision rests on. Each entry says what was decided, why, what it rests on and
how it was checked. Add an entry wherever a decision is made; do not rewrite
history: mark a decision *replaced* and link the new one.

How changes are tested is in [TESTING.md](../TESTING.md). What each check covers
and how well it is measured is in [COVERAGE.md](../COVERAGE.md).

## 1. Goal and scope

- **Own skills next to the built-in reviews.** The skills review a change the
  way its author's projects need: against written project rules, with one
  narrow question per reviewer, and read-only. They started as personal skills
  used on large .NET codebases, many of whose changes are written by AI
  agents. On real commits neither built-in tool does better on duplication:
  `/code-review high` finds less with about four times the noise, and
  `/simplify` fully fixes none of the keyed problems
  (`benchmarks/compare-builtin-code-review.md`,
  `benchmarks/compare-builtin-simplify.md`).
- **Five narrow reviewers plus two orchestrators.** Logic, performance,
  security, architecture and test each answer one question. Core (logic,
  performance, architecture) and full (all five) run them in parallel and
  merge. *Why:* a narrow prompt keeps each reviewer's checklist short enough
  to be followed, and a merge step deduplicates.
- **.NET first.** Cases and stack notes cover .NET Framework 4.8, .NET 10,
  Blazor and plain JavaScript. TypeScript and React (React SPA with a .NET API)
  come later: the generic method applies there, but nothing is measured
  (COVERAGE.md marks it "untested stack").

## 2. Decisions about the reviewers

| Decision | Why | Rests on | Checked by |
|---|---|---|---|
| Report only what the change introduces or makes worse; old problems on a Pre-existing line outside the verdict (E1) | v0.1.0 mixed old debt into verdicts and blocked clean changes | Calibration of v0.1.0 (`benchmarks/calibration-v0.1.0.md`) | `pre-existing` traps in 34 cases; full run |
| Try to disprove each Critical/Important finding first and say what was checked (E4) | False findings were the largest cost of v0.1.0 | Calibration; full run | False findings 24 → 6 in the full run |
| Only evidence disproves a finding; "bounded cost" or "the rule's letter holds" does not (F1) | E4 made reviewers argue real defects away (a list virtualization, a retry that defeats a limit) | Losses checked by hand in `benchmarks/full-run-a79f1eb.md` | **Not yet measured**: the F1 round was stopped midway |
| Skipped or disabled test counts as a missing test, Important; `.only` that turns off other tests is Critical (F1) | Severity drifted on test cases | Full run | Not yet measured |
| Architecture reviewer checks the project's written rules and quotes each broken rule word for word (R1) | Rules files are where a team writes its architecture down; a quoted rule is checkable | Author's own projects keep rules in CLAUDE.md and `.cursor/rules` | arch-rule-* cases, orch-full-project-rules |
| Core review includes the architecture reviewer (R2) | Most AI-written changes add structure; logic and performance alone miss it | Full run, orch-core-architecture | Found the layer violation old 0/1 → new 1/1; costs +60% tokens on core |
| A change that does not build is a finding | A reviewer that only reads can approve code that does not compile | Canary | Canary cases |
| Read-only; probes, builds and test runs only in a throwaway copy; tests that reach live systems are never run | Reviewed repositories may hold production configuration | Author's constraint | Review of reports; no case can prove a negative |
| Generated, vendored and build files are left out of the diff | They drown the reviewer and are not reviewable | v0.1.0 | `generated` traps (0 reported in the full run) |
| Stack notes in `references/<stack>.md`, read only for touched stacks | Stack traps without bloating every prompt | Defect classes seen in the author's projects | Stack cases (COVERAGE.md, stack columns) |
| Severity by cost × spread × how soon it bites (architecture), exploitability × impact (security), cost × frequency × growth (performance) | Pattern names alone give wrong severity | Calibration | Severity exact 42/46 → 40/46; still a weak spot |

### Principles for the architecture review (planned, not in the skill yet)

- **Main principle: KISS, but not simpler than needed.** Too complex is a
  finding (a layer, abstraction, pattern or option that does nothing for
  today's requirement). Too simple is also a finding (a requirement, boundary,
  transaction or error path lost). The fix is the simplest correct one.
- **Duplication versus abstraction, both ways.** A copy is acceptable when the
  abstraction would clearly be more complex (for example, separate scripts in
  two applications). Extract on the third copy (rule of three). An abstraction
  that gains flags for each caller is the wrong abstraction (Metz).
- **Abstractions and patterns must make callers' code simpler and shorter**,
  and are used only with a clear benefit.
- **Separation:** logic, mappers and views live apart; no view logic mixed
  with server logic, unless the mixed code is simpler to understand and test.
- **No magic strings or numbers**, especially business thresholds.
- Four more groups: boundaries and contracts, consistency, testability and
  configuration, hygiene.
- From the research of 2026-12-02 (section 4): ask first whether the change
  should exist at all (Google's review guide); Ousterhout's red flags (shallow
  module, pass-through method, information leakage); size of the change as a
  finding of its own.

## 3. How the skills were tested

- **Cases:** two-commit git repositories built by a script, each with an
  answer key: planted findings (file, line ± tolerance, keywords, severity,
  reviewer), traps that must not be reported (pre-existing, generated,
  looks-wrong-but-correct) and the expected verdict. 34 public cases plus one
  private case from real history. Details: [TESTING.md](../TESTING.md).
- **Independence:** cases and keys are written by a separate author agent
  from a brief (`tools/case-author-brief.md`); whoever edits a skill does not
  write or edit cases or keys.
- **Grading:** `tools/grade.py` matches findings by file, line and keywords;
  findings outside the key are judged by a blind adjudicator (old and new
  merged, unlabelled, severity stripped) into `adjudications/`.
- **Old against new:** v0.1.0 (cd77e3b) against the edited version, reviewers
  as Opus subagents reading frozen copies of each version's templates.
  Canary of 7 cases first, then all 35 cases
  ([full-run-a79f1eb.md](../benchmarks/full-run-a79f1eb.md)).
- **Result of the full run:** same recall (46/47), false findings 24 → 6, trap
  hits 7 → 4, verdicts 35/35 → 34/35, tokens +6%. Worse on two cases (a
  defect argued away) and on severity in three; this led to F1.
- **Release v0.2.0**, the 34 public cases
  ([v0.2.0.md](../benchmarks/v0.2.0.md)):
  - recall 45/45, false findings 4, trap hits 0, severity 41/45 exact;
  - tokens +4.6% against v0.1.0;
  - findings outside the keys were judged by a panel: Opus and Sonnet, with
    Fable as the third judge on disputes.
  - **One verdict differs from its key** (`test-good`). The finding is real,
    but the test rubric and the key disagree on its level. It did not block
    the release and is listed for the owner (KNOWN-GAPS M5).

### Known weaknesses of this method

Found by the author and confirmed by the research of 2026-12-02. On
2026-12-02 the tools for E1–E4 were added (`tools/compare.py`,
`tools/panel.py`, `tools/judge-brief.md`, `tools/clone-key.py`, precision in
three numbers in `grade.py`); the results above were obtained before them,
and the first round to use them is the measurement of the architecture
reviewer on real commits.

- **One run per case** shows only large shifts. Runs of the same reviewer
  differ a lot (SWR-Bench: in 5 runs only part of the keyed findings were
  found every time). Planned: 3 runs per case, paired old−new differences,
  errors clustered by case.
- **One adjudicator, and a generous one** (68 of 91 judged real). LLM judges
  over-accept. Planned: 2–3 judges with access to the repository, a strict
  rubric (name the line and the failure), majority vote, agreement reported.
- **Synthetic cases** are easier than real changes, and the skills were tuned
  on 7 of them. Planned: real C# cases (bug-introducing commits found from
  fixes) and the author's real commits, with ground truth from a clone
  detector for duplication (recall only) and from judges for precision.
- **Precision as one number.** Planned: hit / valid but not in the key /
  noise.
- **Skill triggering is not tested** (does the agent pick the right skill).
  Planned: should-trigger and should-not prompts with all skills installed.

## 4. What the decisions rest on

- The author's own architecture rules, written down from daily review of
  AI-written code (section 2, principles).
- The author's notes on common .NET defect classes: check-then-act races,
  sync-over-async, captive dependencies, unbounded `WhenAll`, `async void`,
  detached-entity updates, `Where(Func<>)`, JWT audience, CORS with
  credentials, CSRF and `SameSite`, over-posting, outbox ordering and
  idempotency, cancellation. They are planned for the stack notes.
- Prior art checked on 2026-12-02: third-party .NET skill sets, Anthropic's
  review plugins, C# defect datasets and a clone detector
  ([prior-art.md](../benchmarks/prior-art.md)). Real C# cases will come first
  from SWE-bench-Live (fixes newer than the model's cutoff), built by blaming
  the lines a fix removes.
- Research of 2026-12-02, four areas:
  - **Human code review:** Google engineering practices (what to look for,
    small changes), Bacchelli & Bird (ICSE 2013), Mäntylä & Lassenius (TSE
    2009: about 75% of review findings are about evolvability, not bugs),
    Bosu et al. (MSR 2015: useful comments), Ousterhout's red flags, Metz on
    the wrong abstraction.
  - **AI reviewers:** Cursor Bugbot, Anthropic Code Review and
    `claude-code-security-review`, OpenAI's Codex reviewer, Greptile,
    CodeRabbit, Qodo, GitHub Copilot code review, ByteDance BitsAI-CR (arXiv
    2501.15134), Atlassian RovoDev (arXiv 2601.01129), Google AutoCommenter
    (arXiv 2405.13565). Common ground: a separate verification step per
    finding, explicit do-not-report lists, rule citations, learning from what
    authors dismissed. Nobody publishes how well they review duplication or
    over-engineering.
  - **Evaluating reviewers:** CR-Bench (arXiv 2603.11078), SWR-Bench (arXiv
    2509.01494), c-CRAB (arXiv 2603.23448), Sphinx (arXiv 2601.04252),
    Martian Code Review Bench, SWE-Sharp-Bench (arXiv 2511.02352), "Adding
    Error Bars to Evals" (arXiv 2411.00640), studies of LLM-judge bias.
  - **Architecture problems:** clone detection (Type 1–4,
    microsoft/near-duplicate-code-detector, PMD CPD, SonarQube), CodeScene
    hotspots and change coupling, NsDepCop-style dependency rules, smell
    detectors, GitClear and DORA reports on AI-assisted code, LLM-plus-tool
    smell detection (iSMELL, ASE 2024).

## 5. Rejected options

| Option | Why not |
|---|---|
| jscpd from npm for clone detection | No download without a security review; a stdlib Python scanner plus the Microsoft detector (read before building) cover it |
| Roslyn analyzers, ArchUnitNET or NetArchTest on the reviewed codebases | They need a build, and some reviewed repositories must not be built (production configuration). Kept for repositories that may be built |
| Manual labelling of cases or findings by the author | The author does not want it. Replaced by independent case authors, several judges and short A/B choices on questions of taste |
| Fewer agents to save budget (for example 2 instead of 3) | Quality comes first; fewer items per week instead |
| A separate verifier agent now (R1) | Planned after release, for all skills at once, with its own measurement |
| Several passes per review by default (R2) | Cost multiplies; only for a full review before release or for large diffs, and only if a measurement shows enough gain |
| Re-running v0.1.0 | Its results on all 35 cases already exist |
| Installing third-party .NET skill sets (dotnet-skills, dotnet-agent-kit, awesome-copilot .NET items) | No review method in them; they compete with our skills for the same prompts, push structure KISS rules reject, cost 3k–9k tokens per session, and some hooks rewrite files. About 30 of their checks are borrowed instead ([prior-art.md](../benchmarks/prior-art.md)) |
| Roslyn MCP server on reviewed code | It loads solutions through MSBuild, which runs the repository's targets and generators: not allowed on code that must not be built |
| Copying Anthropic's security exclusion list | It drops open redirect, DoS, ReDoS and resource leaks, which our keys count as defects |

## 6. Open questions and limits

The full list, with evidence, is [KNOWN-GAPS.md](KNOWN-GAPS.md). In short:

- F1 is measured on 8 cases only (`benchmarks/fix-round-f1.md`). The
  severity over-rating is not fixed.
- The v0.1.0 architecture reviewer, measured on 6 real commits with 3 runs
  each, finds 25% of the keyed duplication; the synthetic case finds all of
  it. The current architecture reviewer is not measured on real commits yet.
  The checks for over-engineering (`arch.abstraction-fit`, `arch.need`) have
  no case at all.
- Real-commit results are published without names or code: anonymised
  exports in `benchmarks/results/graded/`, shown apart from synthetic results
  in `COVERAGE.md`.
- The built-in `/code-review` and `/simplify` were measured against the v0.1.0
  architecture reviewer only, on 4 real commits with duplication keys. Code
  growth and over-engineering have no real-commit keys yet (plan item 25).
- TypeScript and React: no notes, no cases.
- Severity agreement is the weakest metric (40/46).

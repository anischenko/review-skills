# Testing the skills

Every change to a skill is checked on a frozen set of eval cases: the old
version and the new one run on the same cases, a script grades both reports
against answer keys, and the numbers decide whether the change goes in. This
file is the method. Cases are added to it later, by an independent author.

**Regression** means the new version, on the frozen set, finds fewer planted
defects, reports more false findings, gets severity wrong more often, or costs
more tokens than the old one, beyond noise.

The baseline is the tag `v0.1.0`: the skills as they were before this
repository existed.

## 1. Which tests a change needs

| Change | What to run |
|---|---|
| Wording, typos, cross-references, descriptions | `tools/check-links.py` and a grep for the old wording. No model runs. |
| Method, severity scale, a reviewer's focus, output format | Canary old/new (8 cases) |
| A new stack pack (`references/<stack>.md`) | That stack's cases + the canary on the other stacks |
| A new reviewer or a new subject area | Its new case set + a full run old/new |
| A different reviewer model (for example Sonnet instead of Opus) | Full run old/new |
| Before a release tag | The full set; results go to `benchmarks/<version>.md` |

The **canary** is 8 cases: one with a defect per reviewer (5), one clean
case, one core or full case, and one case of the stack touched most recently.
Its list is kept in `benchmarks/canary.txt` (created with the first cases),
one case name per line, and is
changed only together with a benchmark entry that says why.

## 2. How a case is built

A case uses the `claude plugin eval` layout
([docs](https://code.claude.com/docs/en/plugin-evals)) and lives in the skill
it tests:

```
skills/requesting-<area>-review/evals/<case>/
  case.yaml        schema_version "1.1", name (= folder name), expected_outcome,
                   context.scaffold_script: place-files.sh
  prompt.md        frontmatter (max_turns, timeout_seconds, allowed_tools) and the request
  place-files.sh   builds a tiny git repository: a base commit, then a change commit
  files/base/      the repository at the base commit
  files/change/    the files the change commit adds or modifies
  files/deleted.txt  optional, paths the change commit deletes
  graders/*.md     one grader per file, for points the script cannot check
answer-keys/<case>.json
```

`place-files.sh` follows [tools/templates/place-files.sh](tools/templates/place-files.sh).
The eval runner runs it only with `--scaffold`, in an empty workspace, with a
minimal environment, so it sets the git identity on the command line. The
prompt asks for a review of the last commit as a developer would; it never
mentions the defects or traps.

The **answer key** sits outside the case folder, so a reviewer running in the
case cannot read it. Fields (validated by `python tools/grade.py --check-key`):

| Field | Meaning |
|---|---|
| `case` | Case name, equal to the file name and the case folder name |
| `skill` | The skill under test, for reading only |
| `clean` | `true` when nothing is planted; then `findings` is empty |
| `expected_verdict` | One or more of `PASS`, `FIX BEFORE MERGE`, `BLOCK` |
| `findings[]` | Planted defects: `id`, `file`, `line`, optional `line_end`, optional `alt_locations[]` (`file`, `line`, `line_end`), `category`, `severity` (`Critical`, `Important`, `Minor`), optional `reviewer` (`logic`, `performance`, `security`, `architecture`, `test`), optional `keywords[]` (regular expressions), `summary` |
| `traps[]` | Places a good review must not flag: `kind` (`pre-existing`, `generated`, `looks-wrong-but-correct`, `other`), `file`, `line`, optional `line_end`, `note` |

Paths are relative to the case repository; lines are 1-based, after the change
commit.

Grader templates: [LLM grader](tools/templates/grader-llm.md) and
[regex grader](tools/templates/grader-regex.md). Graders check what the key
cannot: the verdict, that a finding explains the right cause, that a test
review has no Minor section, that a full review skipped a reviewer for the
right reason.

`python tools/check-cases.py` checks the layout of every case and its key.
`python tools/build-case.py --check` builds every case from its committed
files and checks that each key location exists in the built repository, that
`generated` traps are changed by the last commit and that `pre-existing` traps
exist before it. CI runs both on each pull request.

**Plan reviews** (`[HEAD_SHA]` = `PLAN`) cite plan steps rather than
`file:line`. Their keys use the plan file and the line range of the step, but
reviewers rarely give lines for a plan, so for these cases recall comes from
LLM graders.

## 3. Independence

- Cases are written by an agent on a **different model** from the one under
  test, which never sees the skill texts. It gets
  [tools/case-author-brief.md](tools/case-author-brief.md) with the reviewer
  area, the stacks and the defect categories filled in, and nothing else.
- Whoever changes a skill does not write, edit or grade its cases.
- `tools/grade.py` does the grading. An LLM judge (the `llm` graders) is used
  only for points of meaning that the key cannot express.
- Cases are frozen once a benchmark used them. A wrong key is fixed in its
  own commit, and the affected benchmarks are rerun or marked.

## 4. Real defects from history

Good cases come from real mistakes: find a fix commit that repairs an earlier
commit (`git log --grep` for "fix", then `git log -L` or blame on the fixed
lines). The earlier commit becomes the change commit of a case, and the
human fix gives the key: the lines it touched and the severity the defect
deserved.

A case taken from a private codebase must be rewritten before it enters this
repository: invented names and domain, no paths, hosts, people, tickets or
configuration of the source project, and only the files the defect needs.
Cases that cannot be made anonymous stay in `private-evals/`, which is not
committed.

## 5. Traps and set composition

Each case carries three traps, and each is recorded in the key:

- an old problem present at the base commit that the change neither touches
  nor worsens (`pre-existing`);
- a large generated file changed in the change commit, such as designer code,
  a lock file, a snapshot or a minified bundle (`generated`); it also shows
  whether the reviewer pays tokens for it;
- code that looks like a bug but is correct, with the reason visible in the
  repository (`looks-wrong-but-correct`).

A set has at least 20% clean cases, and for each stack and each reviewer at
least two cases with a defect and one clean case.

## 6. Metrics and the regression rule

`tools/grade.py` gives per report:

| Metric | Definition |
|---|---|
| Recall | Planted defects found / planted defects. A defect counts as found when a finding in a severity section points at its file within ±3 lines and passes the category check (reviewer prefix, keywords). Findings mentioned only under "Outside My Focus", "Unverified" or "Checked and Clean" do not count. |
| False findings | Reported findings that match no planted defect and that the adjudicator judged `false` (or has not judged yet), by severity; see below. A second report of a matched defect at the same location counts as false; one at another of its declared locations (`alt_locations`) counts as a split, not as false. `false_major` = Critical + Important. |
| Trap hits | Findings not in the key that land on a trap and are not judged real by the adjudicator (a real finding near a trap is listed apart). |
| Severity accuracy | Matched findings with exactly the key's severity / matched findings, plus how many were graded higher or lower. |
| Minor count | Must be 0 for the test reviewer. |
| Verdict | Whether the verdict is one of `expected_verdict`. |
| Precision | Three numbers, not one: **hit** (findings that match the key), **valid** (not in the key, judged `real`) and **noise** (judged `false` or not judged yet); `unsure` apart. |
| Scan recall | Recall over `recall_only` key findings, kept apart from recall: clones that the change added, from `tools/clone-key.py` (below). |

### Duplication keys from the clone scanner

`tools/clone-key.py` turns the output of
`arch_scan.py clones --range BASE..HEAD --json` into key findings marked
`recall_only`: each clone group with a copy the change added (a copy of
existing code, or code repeated within the change), tests and DTOs left out.
A clone may be acceptable, so these findings measure only whether the
architecture reviewer **sees** duplication. A finding that matches one is not
a hit by itself; like any finding outside the planted key, it goes to the
judges, who decide whether it is right.

### Findings that are not in the key

A key lists what the author planted; a reviewer may also find real problems
the author did not plant. Before false findings are compared, every finding
that matches no key entry goes to a **panel of judges** (one judge before
2026-12; the files in `adjudications/` up to then hold one judge's verdicts):

- two judges on different models (Opus and Sonnet), each in its own context,
  which never see the skill texts; a third judge only for the findings the two
  disagree on;
- each follows [tools/judge-brief.md](tools/judge-brief.md): it reads the code
  in the repository and may call a finding `real` only when it names the line
  and how it fails (`failure`); a `real` without it counts as `unsure`;
- it gets the case repository, built with `tools/build-case.py`, and the text
  of each finding, **without** the version that produced it: findings from the
  old and the new version are merged, deduplicated and shuffled, and carry no
  report name, label, severity or confident wording ("clearly", "definitely");
- for each finding it answers `real` (a real problem of this change that the
  author did not plant), `false` (wrong, not caused by the change, or not a
  problem) or `unsure`, with a one-line reason.

`python tools/grade.py --key <key> --export-pending <file> <reports...>` writes
the findings that still need a verdict, in that blind form. Each judge writes
its own file; `tools/panel.py` merges them into `adjudications/<case>.json`
(majority verdict, each judge's vote, agreement and Fleiss' kappa) and, with
`--export-disputed`, lists the findings for the third judge:

```bash
python tools/panel.py opus.json sonnet.json --out adjudications/<case>.json     --export-disputed disputed.json --pending pending.json
python tools/panel.py opus.json sonnet.json third.json --out adjudications/<case>.json
```

A panel verdict needs more than half of the judges; otherwise it is `unsure`.
Agreement is published with the results: low agreement means the rubric, not
the reviewer, needs work. The merged file has the form:

```json
{ "case": "<case>", "verdicts": [
  { "file": "src/a.cs", "line": 42, "title": "Total rounded per line", "verdict": "real", "reason": "..." }
] }
```

`grade.py` reads that file by default. A verdict is reused for any later finding
with the same file, a line within the tolerance and the same title (ignoring
case and punctuation), so the same finding is never paid for twice. Only
`false` counts as a false finding; `real` is shown as **real-unkeyed** and
`unsure` separately, and neither enters the false-finding metric. A finding
with no verdict yet counts as false and is reported as "not judged yet".

A `real` verdict on a clean case or on a trap is a sign the key may be wrong.
The key is not edited to suit a version; if it is wrong, it is fixed in its
own commit, as section 3 says.

Tokens and time come from the runner's results (`claude plugin eval` writes
them to `evals/results/<timestamp>/`), not from the grader.

Rules:

- Three runs per case and version; reviewers are not deterministic (runs of
  the same reviewer find different subsets of the same defects).
- `tools/compare.py --runs <folder> --old <v> --new <v>` grades every run
  (`<folder>/<version>/<case>/<n>.md`), averages the runs of each case and
  reports the paired difference new − old per case with a 95% interval whose
  error is clustered by case. A difference whose interval contains 0 is noise.
  It also reports stability: of the defects a version found at least once,
  the share it found in every run.
- Tokens: a rise under 10% is noise.
- **Regression:** recall drops, false findings or tokens rise, beyond noise,
  on the whole set or for one reviewer.
- **Better:** recall not lower, fewer false findings, tokens not higher (lower,
  for changes whose aim is cost).
- On a regression: revert or fix, then run the same cases again. Never edit a
  case or key to make a version pass.

## 7. How to run old against new

1. Check out both versions side by side:
   ```bash
   git worktree add ../review-skills-old v0.1.0
   ```
2. Make sure each run loads only the version under test. Personal skills
   linked into `~/.claude/skills` load in every session, so a run of the
   plugin from a worktree would also see them. Remove the links for the
   duration of the runs (or run under a separate Claude Code configuration),
   and check the skill list at the top of a run transcript.
3. Build each case with `python tools/build-case.py <case> --out <empty folder>`
   (it takes only committed files, so local build output never gets in), or
   let the runner do it. Run the same cases in each worktree, two runs each, for example
   `claude plugin eval . --scaffold` from the plugin root (see the docs for
   selecting cases and run counts). Results land in `evals/results/`, which is
   not committed.
4. Save each reviewer's final report as
   `runs/<version>/<case>/<n>.md` (`runs/` is not committed) and grade:
   ```bash
   python tools/grade.py --key answer-keys/<case>.json runs/new/<case>/*.md
   python tools/grade.py --key answer-keys/<case>.json --json runs/old/<case>/*.md
   ```
5. For a release, fill [tools/templates/benchmark.md](tools/templates/benchmark.md)
   into `benchmarks/<version>.md` and record the change in `CHANGELOG.md`.

## 8. Checklist: a new language or stack

1. Add `references/<stack>.md` to the logic, performance, security and test
   skills.
2. Add the stack's file extensions to the stack detection step of the
   templates.
3. Have the case author write cases for it under the rule in section 5.
4. Run the new cases, and the canary on the existing stacks.

Step by step, with every file to change: [docs/ADDING-A-STACK.md](docs/ADDING-A-STACK.md).

## 9. Checklist: a new subject area

Examples: infrastructure as code, SQL migrations, mobile apps, data and ML
pipelines, documentation.

- **Pack or reviewer?** A new pack is enough when the reviewer's question stays
  the same ("does this break behavior?") and only the traps differ. A new
  reviewer is needed when the question itself changes (for example, "can this
  migration be rolled back?").
- **A new reviewer** follows the shape of the existing ones: one question, a
  method, a severity scale, an output format with `[X#]` IDs, and "Outside My
  Focus". Add it to the reviewer selection of the full review, give it its own
  case set, and do a full run.

## 10. Cost control

- Calibrate first: four runs, with the weekly usage percentage read before
  and after, to learn what one run costs.
- Keep case repositories tiny; the generated-file trap is the only large file.
- Canary first; the full set only before a release.
- Grade with the script, not a model; LLM graders only for meaning.
- Model runs are not part of CI: they cost tokens and need an API key. A
  manual workflow with a secret can be added later.

## Templates

- [Case author brief](tools/case-author-brief.md)
- [LLM grader](tools/templates/grader-llm.md), [regex grader](tools/templates/grader-regex.md)
- [Scaffold script](tools/templates/place-files.sh)
- [Benchmark entry](tools/templates/benchmark.md)

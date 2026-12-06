# Adding a stack

How to teach the review skills a new language or framework, for example
TypeScript and React, or Kotlin on Android, and how to prove that it works.
This expands the short checklist in [TESTING.md](../TESTING.md), section 8.
The skills were built and measured on .NET, Blazor and plain JavaScript
([COVERAGE.md](../COVERAGE.md)). Everything below is how this repository is
wired today. Each step names the file it changes.

## 1. First decide: a stack pack here, or a repository of your own

The reviewer method is language-independent: scope, disproving each finding,
severity, the report format, the architecture principles. What is tied to a
stack is small:
- the notes each reviewer reads;
- the list of generated files left out of the diff;
- the offline restore command for probes;
- the eval cases.

| Situation | Better choice |
|---|---|
| The stack ships in the same products as the existing ones (a React front end on a .NET API) | A stack pack in this repository: one review then covers both sides of a change |
| A separate team, a separate product line, nothing shared with .NET (an Android app in Kotlin) | A fork or a new repository based on this one. Keep the method, replace the notes, the exclusions and the cases. Pull method changes from upstream when they are measured here |
| You only want to try the skills | Install them as they are. The method works without notes; see COVERAGE.md for what is measured where |

One set of skills that knows every stack costs every review the time to
choose among the notes, and it makes a measured change on one stack
re-measurable on all the others. A pack is cheap only while its notes are read
when the stack is touched and never otherwise. The routing in step 3 keeps it
that way.

## 2. Write the notes

Add one notes file per reviewer that has stack notes:

```
skills/requesting-logic-review/references/<stack>.md
skills/requesting-performance-review/references/<stack>.md
skills/requesting-security-review/references/<stack>.md
skills/requesting-test-review/references/<stack>.md
```

The architecture reviewer has no stack notes. It reads the project's written
rules and `references/principles.md`, which apply to every stack.

Follow the existing files (`js.md`, `dotnet.md`, `blazor.md` in each folder):
- A title, then one line on what the file covers and what it does not ("Plain
  JavaScript in the browser and in Node. Not TypeScript.").
- Logic notes start with **Where unchanged callers hide** for that stack:
  serialized names, string-based bindings, reflection, generated glue.
- A **Traps** list: one line per trap, concrete enough to look for in a diff
  (the API, the wrong use, the consequence). No general advice such as
  "validate input"; the method already covers it.
- Test notes: the test frameworks, how tests are skipped or focused, how a
  safe fast run is chosen, what a test double cannot prove on this stack.
- Keep each file between about 1 and 4 KB, like the existing ones. A reviewer
  reads it whole whenever the stack is touched, so every line costs tokens on
  every such review.

Write the notes from documentation and real defect classes, not from the
eval cases (section 6).

## 3. Route the reviewers to the notes

In each of the four reviewer templates (`logic-reviewer.md`,
`performance-reviewer.md`, `security-reviewer.md`, `test-reviewer.md`), the
section **Stack Notes** maps file extensions in `--stat` to notes files. Add
one line for the new stack, with the same wording in all four:

```
    - `.kt`, `.kts`, and `.java` in an Android module → `android.md`
```

Map only extensions that belong to the stack without doubt. When one
extension serves two stacks (`.cs` in a Blazor project), say how to tell them
apart, as the Blazor line does.

## 4. Generated files, probes and the scanner

**Diff exclusions.** All five templates (the four above and
`architecture-reviewer.md`) run `git diff` with a list of excluded paths. The
four templates with stack notes also name the excluded kinds in the sentence
below it. Add the stack's generated, vendored and build output to the list in
all five templates, and to that sentence in the four. If they are not excluded, they
drown the review and produce `generated` trap hits. For Android, for example:
- `build/`;
- `.gradle/`;
- generated sources under `build/generated/`;
- Gradle lock files;
- minified or vendored libraries checked into `libs/`.

**Offline probes.** Four templates (all but architecture) forbid downloading
dependencies and give offline restore examples (`dotnet restore --source
<local NuGet cache>`, `npm ci --offline`). Add the stack's equivalent, for
example `./gradlew --offline`. Where a probe needs a device, an emulator or a
service the reviewer cannot start, the template's rule already applies: mark
the probe `not run`.

**Scanner (optional, the largest part).**
`skills/requesting-architecture-review/scripts/arch_scan.py` is written for
.NET, Razor and JavaScript. Without changes it simply finds nothing in the new
stack's files, and the architecture reviewer works from reading and
`git grep`. To cover the stack, change:
- `SOURCE_EXT`: the extensions it reads;
- `DEFAULT_EXCLUDES`: the stack's generated and build paths;
- the keyword list used to normalise identifiers (C# and JavaScript today);
- `TEST_FILE_RE`: the stack's test-file names (`*Tests.cs`, `*.test.js` today),
  so tests stay out of clone detection;
- `project_dirs` and the other places that treat a folder with a `.csproj` as
  a project: they need the stack's project marker (`build.gradle.kts`,
  `package.json`, and so on), or files fall back to their first path segment;
- the structure, layering and DI analyses and `DECL_RE`, which read only C#
  (`class`, `record`, `struct`): extend them or say they do not apply;
- `tools/tests/test_arch_scan.py`: a test with a small fixture of the stack.

## 5. Coverage bookkeeping

- `coverage/checks.json`:
  - add the stack to the top-level `stacks` list (`ts` and `react` are already
    there, and in `EXT_STACK` below, with no notes or cases);
  - in each check that the new notes cover, add `"<stack>": "notes"` to its
    `stacks` field.
- `tools/coverage.py`:
  - map the stack's extensions in `EXT_STACK`;
  - in `stack_cell`, add the stack to the tuple of stacks with no cases yet
    (today `("ts", "react")`), so its method-only checks read
    *method, untested stack*. Remove it from the tuple once its cases exist.
  - `tools/export-results.py` uses the same mapping.
- Run `py tools/coverage.py` and commit the new `COVERAGE.md`.
  `py tools/coverage.py --check` fails while the table is out of date, or
  when a key category has no check.

## 6. Eval cases, by an independent author

The person who writes the notes does not write the cases or the keys
([TESTING.md](../TESTING.md), section 3). Give an independent author, on a
different model from the one under test, that never sees the skill texts,
[tools/case-author-brief.md](../tools/case-author-brief.md) with `[STACKS]` set
to the new stack. The case layout and the answer-key fields are in TESTING.md,
section 2.

The minimum set for a stack ([TESTING.md](../TESTING.md), section 5):
- for each reviewer, at least two cases with a planted defect and one clean
  case (expected verdict PASS);
- at least 20% clean cases in all;
- in every case, the three traps: `pre-existing`, `generated` and
  `looks-wrong-but-correct`. The `generated` trap is what tests step 4.

For the four reviewers with notes that is at least 12 cases. A core or full
review case on the stack is not required by section 5, but it is worth one:
it is the only way to see the reviewers together on that stack.

The brief's examples of generated files (`*.Designer.cs`, migration
snapshots, lock files, minified bundles) and of key paths are .NET and
JavaScript. Tell the author the new stack's equivalents.

Each case is a tiny git repository built by `place-files.sh`: a base commit,
then the change. It must not need the network, a device or secrets to be
reviewed. Then:

```
py tools/check-cases.py
py tools/build-case.py --check
```

## 7. Measure: before, after, and the other stacks

Follow [TESTING.md](../TESTING.md) section 1, row "A new stack pack":
1. **Baseline.** Run the new stack's cases on the skills **without** the new
   notes. That shows what the method alone catches.
2. **After.** Run the same cases with the notes, then grade both
   (`tools/grade.py`, `tools/compare.py`).
3. **Judges.** Findings outside the keys go to a blind panel
   ([tools/judge-brief.md](../tools/judge-brief.md),
   [tools/panel.py](../tools/panel.py)). Use at least two judges, and add a
   third on disagreements.
4. **Canary on the other stacks** (`benchmarks/canary.txt`), old against new.
   It must show that the routing and exclusion edits did not change reviews
   of .NET, Blazor or JavaScript. Add one of the new stack's cases to the
   canary, with a benchmark entry saying why.
5. **Release.** At the next release tag the full set runs, new stack included
   ([benchmarks/v0.2.0.md](../benchmarks/v0.2.0.md) is the latest example).

The pack is done when:
- the notes find at least what the method alone found, with no more false
  findings or trap hits on the new stack;
- the canary shows no regression;
- `COVERAGE.md` shows the stack's checks as measured.

## 8. Record it

- `CHANGELOG.md`: the pack under `[Unreleased]`, marked "not yet measured"
  until step 7 is done.
- `docs/DECISIONS.md`: why the stack was added here and not in a separate
  repository.
- `docs/KNOWN-GAPS.md`: checks the stack has no case for yet, and anything the
  reviewer cannot run on it (devices, emulators, services).

## Checklist

```
[ ] 4 notes files: references/<stack>.md (logic, performance, security, test)
[ ] Stack Notes routing line in 4 templates, same wording
[ ] Generated paths in the diff exclusions and their sentence, all 5 templates
[ ] Offline restore example in 4 templates
[ ] (optional) arch_scan.py: SOURCE_EXT, DEFAULT_EXCLUDES, keywords, TEST_FILE_RE, project marker, C#-only analyses, test
[ ] coverage/checks.json: stacks list and per-check "notes"
[ ] tools/coverage.py: EXT_STACK and the untested-stack tuple; COVERAGE.md regenerated
[ ] Cases and keys by an independent author; check-cases and build-case --check pass
[ ] Baseline without notes, run with notes, judges, canary on the other stacks
[ ] CHANGELOG, DECISIONS, KNOWN-GAPS
[ ] python tools/check-links.py and python -m unittest discover -s tools/tests pass (what CI runs)
```

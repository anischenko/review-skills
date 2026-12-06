# review-skills

Focused code-review skills for [Claude Code](https://claude.com/claude-code).
Each skill dispatches one reviewer subagent with a single question and its own
severity rubric, instead of one generalist reviewer that tries to cover
everything.

| Skill | Question the reviewer answers |
|---|---|
| [requesting-logic-review](skills/requesting-logic-review/SKILL.md) | Does this change break behavior, in the diff or in unchanged callers? |
| [requesting-performance-review](skills/requesting-performance-review/SKILL.md) | Will it be slow or resource-hungry, or degrade as data grows? |
| [requesting-security-review](skills/requesting-security-review/SKILL.md) | What can an attacker do after this change that they could not do before? |
| [requesting-architecture-review](skills/requesting-architecture-review/SKILL.md) | Does the structure fit the system, or will it make it harder to change? |
| [requesting-test-review](skills/requesting-test-review/SKILL.md) | If this behavior broke tomorrow, would a test fail? |
| [requesting-core-review](skills/requesting-core-review/SKILL.md) | Logic + performance in parallel, merged into one verdict |
| [requesting-full-review](skills/requesting-full-review/SKILL.md) | All five reviewers in parallel, merged into one verdict |

Every reviewer reads the git range itself, leaves generated and vendored files
(designer code, lock files, minified files, snapshot JSON, `bin`/`obj`/`dist`)
out of the full diff, stays read-only, and reports in a fixed format:
`### Verdict`, findings by severity as `[X#] Title: file:line`, then
"Checked and Clean", "Declined to Judge" and "Outside My Focus".

## Install

### As personal skills (link the folders)

Clone the repository and link each skill folder into `~/.claude/skills/`, so
edits in the clone take effect immediately.

Windows (PowerShell; a directory junction needs no admin rights):

```powershell
git clone https://github.com/anischenko/review-skills.git
cd review-skills
Get-ChildItem skills -Directory | ForEach-Object { cmd /c mklink /J "$env:USERPROFILE\.claude\skills\$($_.Name)" $_.FullName }
```

macOS / Linux:

```bash
git clone https://github.com/anischenko/review-skills.git
cd review-skills
for d in skills/*/; do ln -s "$PWD/$d" ~/.claude/skills/; done
```

Start a new Claude Code session and the skills appear in the skill list.

### As a plugin

The repository also carries a plugin manifest in
[`.claude-plugin/plugin.json`](.claude-plugin/plugin.json). Installing through
a marketplace is not set up yet.

## Usage

Ask for a review in plain words ("run a logic review of this branch", "full
review before merge"), or let Claude pick the skill from its description. The
skill tells Claude how to fill the reviewer template (`[DESCRIPTION]`,
`[PLAN_OR_REQUIREMENTS]`, `[REPO_PATH]`, `[BASE_SHA]`, `[HEAD_SHA]`) and how to
act on the verdict.

## Repository layout

```
.claude-plugin/plugin.json   plugin manifest
skills/<skill>/              SKILL.md, the reviewer template, evals/
skills/requesting-architecture-review/scripts/arch_scan.py   read-only scanner: clones, growth, structure, smells
answer-keys/                 expected findings per eval case, kept apart from the cases
tools/                       grading, coverage and link-check scripts, brief for case authors
coverage/checks.json         every check the skills make, source of COVERAGE.md
benchmarks/<version>.md      results of full eval runs per release
benchmarks/results/          per-key results of graded runs, read by tools/coverage.py
COVERAGE.md                  what each check covers, per stack, and how well it is measured
docs/DECISIONS.md            why the skills look as they do, how they were tested
docs/ADDING-A-STACK.md       how to add a language or framework, and how to measure it
TESTING.md                   how changes to the skills are tested
CHANGELOG.md
```

## Testing

Changes to the skills are checked against a frozen set of eval cases, old
version against new. See [TESTING.md](TESTING.md). What each check covers and how
well it is measured: [COVERAGE.md](COVERAGE.md). Why things are the way they are:
[docs/DECISIONS.md](docs/DECISIONS.md). Adding a language or framework:
[docs/ADDING-A-STACK.md](docs/ADDING-A-STACK.md).

## License

[MIT](LICENSE)

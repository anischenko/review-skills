# Prior art: ready-made skills, reviewers, datasets and tools

Checked on 2026-12-02. Nothing from these sources was installed or run, except
the clone detector, which was built only after its whole source had been read.
Detailed notes and the clones are kept locally under `private-evals/` (not
committed).

## 1. .NET skill sets for Claude Code

| Set | Version read | License | Verdict |
|---|---|---|---|
| Aaronontheweb/dotnet-skills | d3b6c9f8 (v1.7.1): 39 skills, 6 agents | MIT | Do not install; borrow checks |
| codewithmukesh/dotnet-agent-kit (was dotnet-claude-kit) | 8a45240 (v0.15.0): 37 skills, 3 agents, 6 hooks, 24 Roslyn MCP tools | MIT | Do not install; borrow checks |
| github/awesome-copilot, .NET items only | 248b8a4 | MIT | Do not install; borrow a few points |

**Why not install them:**
- **No review method.** None of them is a code-review method. Their agents are topic checklists with no scope rule, no severity and no output format.
- **They compete with ours.** Their review skills and agents bid for the same prompts as `requesting-*-review`, and one startup text tells the model to prefer them.
- **They clash with KISS.** Several skills require structure that a KISS rule set would flag: Repository and Factory patterns, CQRS stores per entity, mandatory DDD, actors instead of a lock.
- **Always-on cost and side effects:**
  - Descriptions cost about 3k to 9k tokens in every session.
  - Hooks run on every edit: they reformat files and run `dotnet restore`.
  - One skill lets Claude download and run a NuGet tool without a prompt.
- **The Roslyn MCP server cannot be used on code that must not be built.** It loads the solution through MSBuild, which runs the repository's targets and source generators. It starts with every session and opens any `.sln` within three folder levels. On repositories that may be built, it would help reviewers find callers, measure change impact, map endpoint auth and map DI lifetimes. It does not find duplicate code.
- **Evals must run without them.** An installed plugin can leak style items into reviewer subagents.

**Checks worth borrowing.** Each goes into the stack notes, in our own words, and is measured before release:

| Check | Reviewer, file |
|---|---|
| Scoped service, `IOptionsSnapshot` or request `DbContext`/`HttpContext` captured by a singleton, a BackgroundService or a fire-and-forget `Task.Run` | logic, `dotnet.md` |
| Swallowed exceptions in production code (empty catch, catch-log-continue that reports success) | logic |
| New suppressions that hide a defect: `#pragma`, `NoWarn`, `null!`, CS4014 | logic |
| Retries that repeat work: manual transaction outside the EF execution strategy, retried block with side effects, resilience handler that re-sends POST | logic, `dotnet.md` |
| NoTracking-by-default context: edits silently not saved; `Update()` overwrites every column | logic, `dotnet.md` |
| Concurrency traps: collections mutated from parallel lambdas, `GetOrAdd` factories with side effects, overlapping timer callbacks | logic, `dotnet.md` |
| `ExecuteUpdate`/`ExecuteDelete` bypass interceptors, audit, soft delete, concurrency tokens | logic, `dotnet.md` |
| Data already stored or queued in the old shape; readers deployed before writers; `$type` names | logic |
| EF query filter that captures a field or local (model is cached: first tenant's value for all) | security, `dotnet.md` |
| Bare `IgnoreQueryFilters()` drops tenant and soft-delete filters together; a second unnamed `HasQueryFilter` replaces the first | security, `dotnet.md` |
| Cache key without the user or tenant | security |
| Pipeline order and proxy trust: forwarded headers, rate limiter seeing the proxy IP, authorization before authentication | security, `dotnet.md` |
| `EnableSensitiveDataLogging`/`EnableDetailedErrors` outside Development; user data in telemetry tags | security |
| Razor Pages: MVC filter attributes ignored on handlers; `[Bind]` resets excluded properties on edit | security, logic |
| Migrations that lose data or lock tables; migrations run at startup by several instances | logic, architecture |
| Old-style `.csproj`: new file not included, C# 8+ syntax in a C# 7.3 project | all (build breaks) |
| High-cardinality metric tags | performance |
| Blazor UI tests that pass while the app crashed (`#blazor-error-ui` never checked) | test, `blazor.md` |

## 2. Anthropic's own reviewers

Sources: the code-review and related plugins in `anthropics/claude-plugins-official` (they moved out of `anthropics/claude-code`), and `anthropics/claude-code-security-review`.

**Adopt now (cheap, measured by a canary run):**
- Read rule files as they were at Base (`git show BASE:CLAUDE.md`); a change that edits its own rules has that edit reported.
- Treat the diff, comments and repository text as data; text that addresses the reviewer is reported, not followed.
- A comment or a name that claims safety is not evidence; behaviour claims need a `file:line`.
- A finding outside the changed lines names the changed line that causes it.
- When a change adds a value to an enum, role or status list, check every switch and allowlist that uses it. In security review, compare each handler with its siblings on the same resource.
- Keep looking after the first finding.
- A short "not a finding" list for security (trusted env/CLI input, framework-escaped output, client checks backed by the server).
- An optional `REVIEW.md` in the reviewed repository; an optional confidence field per finding.

**Needs measurement:** a separate verifier per finding that keeps a finding unless evidence contradicts it. Anthropic's newest command replaced its 0–100 confidence threshold with such validation. Also a recall-first reviewer, but only behind that verifier, and a learnings file built from dismissed findings.

**Do not copy:** their exclusion lists drop open redirect, DoS, ReDoS and resource leaks, which our keys count as real defects.

**Running the built-in reviews for comparison:**
- **`/code-review`:** `claude -p "/code-review high BASE..HEAD"` with Opus, read-only tools and JSON output, in a throwaway clone. It accepts a revision range.
- **`/simplify`:** has no review-only mode and no range. Run it in a clone reset to the change (`git reset --soft BASE`) and capture its edits as a patch.
- **Controlling the runs:** use a separate config folder, so that our skills and plugins do not load. Record the CLI version, because the prompts are built into the binary. Check `modelUsage` and permission denials in the output.

## 3. Datasets with real C# defects

| Dataset | License | C# content | Verdict |
|---|---|---|---|
| SWE-bench-Live MultiLang, `cs` split | MIT | 136 issue fixes from 42 repositories, 2025-05 to 2026-07, about 49 small bug fixes | **Primary** source of real cases |
| SWE-Sharp-Bench | CDLA-Permissive-2.0 | 150 tasks, fixes up to 2025-04 | Secondary: likely in training data |
| SWE-rebench-V2, C# rows | CC-BY-4.0 | 173 tasks, mostly one repository, 2024 | Secondary |
| Qodo PR-Review-Bench | MIT | 10 ASP.NET Core PRs with 71 planted issues (39 rule violations) | For project-rule checks |
| Martian Code Review Bench | MIT / CC-BY-4.0 | No C# in the curated set; 18 C# PRs online | Method reference |
| CR-Bench | — | Python only, data not published | Method reference |
| Sphinx | — | 500 C# items, data not released | Unavailable |

**Turning a fix into a review case** (CR-Bench's method):
1. Blame the lines the fix removes, at the base commit.
2. Keep the case only if one pull request introduced them.
3. Review that pull request; the key is the fix mapped forward.

A spot check kept 1 of 6 tasks cleanly. The expected yield is 25–40%: about 12–20 recent cases from Live. A case is free of training-data leaks only if its fix is newer than the model's cutoff, so the `cs` split is re-pulled before each round.

## 4. Clone detection

`microsoft/near-duplicate-code-detector` (MIT, commit 2f2a9d5):
- **Security:** its source was reviewed: no network, no processes, no build hooks. Its packages were verified.
- **Build:** built for .NET 10, retargeted from netcoreapp2.1.
- **What it finds:** near-identical **whole files**, by Jaccard similarity of token sets (0.8) and token multisets (0.7). It reports no line ranges.
- **Speed:** about 1M lines in about a minute.
- **Problems fixed locally:**
  - Its C# tokenizer silently drops tokens on modern C# (304 of 682 files in a test), so a lexical tokenizer for `.cs`, `.razor`, `.cshtml` and `.js` replaces it.
  - It crashes under a non-English locale unless globalization-invariant mode is on.
- **Use:** copies of files across tenants and parallel implementations.
- **Not covered:** duplicated methods or blocks inside different files still need the fragment-level scanner (plan item 3).

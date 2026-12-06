# .NET notes for the test reviewer

xUnit, NUnit and MSTest on .NET Framework and .NET (Core and later).

## Tests that cannot fail or are switched off

- No assertion, or only `Assert.NotNull`; an assertion inside a callback or async lambda that never runs.
- `async void` test methods: the runner may not wait for them.
- `[Ignore]`, `[Fact(Skip = "...")]`, `[Explicit]`, `Assert.Inconclusive` added; `[Trait]` or `[TestCategory]` used to drop a test from normal runs.
- Expected values computed by the production code or a copy of its formula.
- Moq or NSubstitute: only `Verify`/`Received`, `It.IsAny` everywhere, or a mock of the class under test.
- Snapshot and approval tests (Verify, ApprovalTests, Snapshooter): received files accepted wholesale.

## Determinism and isolation

- `DateTime.Now` or `UtcNow` in the code under test with no clock abstraction; culture-dependent formatting in assertions.
- Static or shared `DbContext`; the EF InMemory provider does not enforce constraints or translate queries like SQL Server. It has no real transactions or concurrency tokens, so a test of a race, a rollback or a unique constraint on InMemory proves nothing. Those need a real database (SQLite at least, better the production engine).
- Tests that read real configuration (`appsettings*.json`, `app.config`, connection strings to shared or production systems) or call real HTTP endpoints. Check project instruction files for which test projects reach live systems.

## Running

- `dotnet test <project or solution> --filter "Category!=Live"` excludes an xUnit trait or NUnit category; MSTest uses `TestCategory!=Live`.
- .NET Framework test projects may need Visual Studio's test runner or `vstest.console`; if no runner is available, say so instead of guessing.
- Check for test projects in the solution that no command runs.

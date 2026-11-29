# Blazor notes for the test reviewer

bUnit. Read `dotnet.md` too.

- **Markup instead of behavior:** `MarkupMatches` on a whole component breaks on any formatting change and still misses the behavior. Prefer finding elements and asserting the state they show after an action.
- **Async rendering not awaited:** assertions run before `OnInitializedAsync` finishes. Use `WaitForState` or `WaitForAssertion`.
- **JS interop:** loose mode hides missing interop calls; set up the calls the component should make and verify them.
- **Real services** (HTTP, database, file system) registered in the test context's services.
- **Lifecycle not covered:** parameters set only once, so re-render with new parameters, prerender double initialization and `@key` behavior are never exercised.
- **Navigation:** `NavigationManager` changes not asserted after an action that should navigate.

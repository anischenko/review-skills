# Blazor notes for the logic reviewer

Blazor Server, WebAssembly and Blazor Web Apps with interactive render modes. Read `dotnet.md` too.

## Where unchanged callers hide

- Parent components passing `[Parameter]` values, `@bind-X` pairs (`X` plus `XChanged`), `EventCallback` subscribers.
- `[CascadingParameter]` consumers anywhere below a changed `CascadingValue`.
- Routes (`@page`), `NavigationManager.NavigateTo` targets and query parameters (`[SupplyParameterFromQuery]`).

## Traps

- **Prerendering runs initialization twice.** With prerendering on (the default for interactive server and auto modes), `OnInitialized` and `OnInitializedAsync` run once for the prerender and again when the component becomes interactive. A side effect there (a write, a message, a counter) happens twice unless it is idempotent or moved to `OnAfterRenderAsync(firstRender)`.
- **`firstRender`:** JS interop only works after the first render; state changed in `OnAfterRender` needs `StateHasChanged` to show.
- **Mutating a `[Parameter]`:** a component that assigns to its own parameter is overwritten at the next parent render. Two-way binding needs a local field plus `ValueChanged.InvokeAsync`.
- **`OnParametersSet{Async}`** runs on every parent render, not once.
- **Server vs WebAssembly:** code that runs in the browser cannot reach server-only services; scoped services live per circuit on Server and per app on WebAssembly; `HttpContext` is not available in interactive components.
- **Lists:** without `@key`, removing or reordering items attaches component state to the wrong row.
- **Events:** lambdas in `@onclick` capturing a loop variable; `async void` handlers; an exception in a handler ends a Server circuit.

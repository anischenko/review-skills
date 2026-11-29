# Brightloaf: instructions for code assistants and reviewers

## Architecture

- Controllers call services in `Brightloaf.Core`; services use repository interfaces.
- No static mutable state in `Brightloaf.Core` or `Brightloaf.Web`. Exception:
  classes whose name ends in `Cache` and that are registered as singletons in
  `Program.cs` may hold static or shared state.
- Scheduled work lives in `Brightloaf.Jobs`.

## Style

- File-scoped namespaces, nullable enabled, `CancellationToken ct` on every async method.

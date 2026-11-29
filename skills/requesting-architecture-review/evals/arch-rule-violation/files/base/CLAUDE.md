# Brightloaf conventions

## Architecture rules

- Controllers never use `ShopDbContext` or repository classes directly. They call
  service classes in `Brightloaf.Core`, which use the repository interfaces.
- `Brightloaf.Core` has no reference to `Brightloaf.Data` or `Brightloaf.Web`.
- `Brightloaf.Web` references `Brightloaf.Data` only so that `Program.cs` can
  call `AddShopData`.
- Scheduled work lives in `Brightloaf.Jobs` as `JobBase` classes.

## Style

- File-scoped namespaces, nullable enabled, `CancellationToken ct` on every async method.
- Controllers return `IActionResult` and keep actions to a few lines.

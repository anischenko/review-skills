# Shop

Three projects under `src/`:

- `Shop.Core`: domain models, services and repository interfaces. No reference to EF Core or to Web.
- `Shop.Data`: EF Core `ShopDbContext`, migrations and repository implementations. References Core.
- `Shop.Web`: ASP.NET Core MVC. References Core only.

Architecture rule: Web never references Data directly. Controllers reach the database only through Core services, which use the repository interfaces defined in Core. Data is registered in the composition root with `AddShopData()`.

Data notes:
- `Product.PackSize` of 0 means the product is sold singly, without a pack.
- Quantities are whole units.

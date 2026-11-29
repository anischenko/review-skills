# Brightloaf architecture

- `Brightloaf.Core` holds entities, business rules and service classes. It has no reference to Data or Web.
- `Brightloaf.Data` holds the EF Core context and repository implementations of interfaces declared in Core.
- `Brightloaf.Web` holds controllers. It references Data only so that Program.cs can call `AddShopData`.
- `Brightloaf.Jobs` is the console project that runs scheduled jobs.
- Slugs come from `SlugGenerator`, caching goes through `ICacheStore`.

# Seasonal collections: implementation plan

## Goal

Shoppers can browse seasonal collections (for example "Autumn Bakes") at
`/collections/{slug}`. A collection groups products and may carry a seasonal
discount percentage. The listing page is busy during campaigns, so it has to
be cached.

## Requirements

- Collections have a name, a URL slug, an optional discount percentage and a
  start and end date.
- The listing and the detail page show discounted prices while the collection
  is active.
- The listing must survive a campaign traffic spike without hitting the
  database on every request.
- Order confirmation e-mails are out of scope.

## Steps

### 1. Data model

Add a `Collection` entity (Id, Name, Slug, DiscountPercent, StartsUtc,
EndsUtc) and a `CollectionProduct` join entity to `Brightloaf.Core/Catalog`.
Add the DbSets and an EF migration in `Brightloaf.Data`. Declare
`ICollectionRepository` in Core.

### 2. Slugs

Collection URLs use a slug. In `CollectionsController` add a private
`MakeSlug(string name)` that lower-cases the name and replaces spaces with
hyphens. The controller stores the result in `Collection.Slug` when an editor
saves a collection. Duplicates are rejected by a unique index on the column.

### 3. Seasonal discount

`CollectionRepository.ListWithPricesAsync` in `Brightloaf.Data` projects each
product with `Price * (1 - DiscountPercent / 100)` inside the LINQ query, so
the database does the arithmetic, and returns `CollectionSummary` rows with the
final price. The controller returns those rows as they are.

### 4. Caching

`CollectionRepository` keeps a `static ConcurrentDictionary<string,
CachedList>` holding the listing results with a 5 minute expiry. Saving a
collection clears the dictionary.

### 5. Endpoints

Add `CollectionsController` with `GET /collections` and
`GET /collections/{slug}`, both calling `ICollectionRepository`.

### 6. Registration

Register `ICollectionRepository` in `ServiceCollectionExtensions.AddShopData`
in `Brightloaf.Data`. `Brightloaf.Web/Program.cs` already calls `AddShopData`,
so it needs no change.

## Rollout

Ship behind the existing `Collections` feature flag. Add controller tests for
the two endpoints.

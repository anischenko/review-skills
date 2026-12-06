# .NET notes for the performance reviewer

.NET Framework and .NET (Core and later), ASP.NET MVC 5 and ASP.NET Core, EF6 and EF Core, SQL Server.

## Data access

- **N+1:** lazy loading, a query per item inside a loop, or a method that queries called per item (look through the callers).
- **`Include` explosion:** several collection includes produce a cartesian product. Prefer projections or split queries.
- **Change tracking on read-only queries:** `AsNoTracking`, or project to a DTO.
- **EF6 `nvarchar` vs `varchar`:** string parameters are `nvarchar` by default. Against a `varchar` column not mapped with `IsUnicode(false)` or `HasColumnType("varchar")`, SQL Server converts the column and scans the index. Check the mapping and the migration.
- **Non-sargable predicates:** `LIKE '%x'`, functions on columns (`.ToLower()`, `.Date`, `Convert`), deep `Skip`/`Take` (OFFSET) on large tables.
- **Materializing too early:** `ToList()` of a large set followed by filtering or paging in memory; `Count()` where `Any()` is enough.
- **A growing table sent whole to the client:** every row returned to the browser or a Blazor component and filtered, sorted or paged there. It is fast in testing and grows linearly in production. Page and filter in the query.
- **`Where(Func<T, bool>)` instead of `Expression<Func<...>>`:** passing a delegate to an `IQueryable` switches it to `IEnumerable` silently and loads the whole table.

## Memory and threads

- Large allocations (over 85 KB) land in the LOH; string concatenation in loops; `ToArray`/`ToList` copies in hot paths.
- `new HttpClient()` per call exhausts sockets; use `IHttpClientFactory` or one shared instance. Undisposed `IDisposable`: streams, readers, `DbContext`.
- Sync-over-async (`.Result`, `.Wait()`, `GetAwaiter().GetResult()`) and blocking I/O on request threads starve the thread pool.
- Static caches or dictionaries with no size limit or expiry; `MemoryCache` without a size limit.
- `Regex` constructed per call instead of a static or compiled instance; reflection per item.
- `Task.WhenAll` over an unbounded list (thousands of parallel calls or queries) with no limit such as `Parallel.ForEachAsync` with `MaxDegreeOfParallelism` or a `SemaphoreSlim`. One `DbContext` shared by parallel tasks throws or corrupts tracking.
- A subscription to a static or singleton event, or a `Timer`, that is never removed keeps every subscriber alive.

## Jobs

- Long transactions over many rows; more than about 5,000 row locks escalate to a table lock.
- Whole-table loads in nightly jobs; no batching; one round trip per entity.

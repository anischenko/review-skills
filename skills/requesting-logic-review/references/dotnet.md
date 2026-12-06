# .NET notes for the logic reviewer

.NET Framework and .NET (Core and later), ASP.NET MVC 5 and ASP.NET Core, EF6 and EF Core.

## Where unchanged callers hide

- Razor views and partials: `Model.X`, `Html.DisplayFor(m => m.X)` and other `*For` helpers, editor and display templates, `ViewBag` and `ViewData` keys.
- JSON read by JavaScript: serialized property names. ASP.NET Core and most Web API setups emit camelCase; MVC 5 `Json()` emits the C# names. A rename or a type change breaks the script, not the build.
- Names held as strings: `nameof`, sort or filter fields taken from the query string, `Include("X")`, route values, resource keys, configuration keys.
- EF mappings and configuration, raw SQL, stored procedures and views that read a changed column.
- Overrides, interface implementations, derived classes, DI registrations, reflection.

## Traps

- **Culture:** `decimal.Parse`, `double.Parse`, `ToString()` and `string.Format` without `CultureInfo.InvariantCulture` on a server whose culture uses a decimal comma (en-ZA, de-DE and others). `ToUpper`, `ToLower` and string comparisons without a `StringComparison`.
- **`DateTime`:** `Now` and `UtcNow` mixed in one comparison or one stored value; `Kind` lost through serialization or EF; `.Date` taken on a UTC value meant as local; `DateTime` where `DateTimeOffset` is needed.
- **LINQ deferred execution:** a query enumerated after its `DbContext` is disposed; enumerated twice (two queries, or side effects twice); a captured variable changed before the query runs.
- **`IQueryable` turned into `IEnumerable` too early:** filters then run in memory, or an expression no longer translates.
- **`.Result` or `.Wait()` on async code:** deadlocks under the classic ASP.NET synchronization context. `async void` loses exceptions.
- **Model binding:** missing or malformed fields become default values (0, null, false) without an error unless validated.
- **Numbers:** `double` for money; integer division; `Math.Round` rounds half to even by default.
- **EF:** partial failure across several `SaveChanges` calls, an untracked entity attached twice, cascade deletes, `Find` returning a tracked stale entity.
- **EF model and migration disagree:** a new migration sets a max length, type, nullability or key the model (attributes, fluent configuration, model snapshot) does not, or the reverse; the next migration silently changes the column back.
- Nullable reference annotations are not checked at run time.
- **Read, check, then write:** a balance, stock, coupon or status is read, checked in code and written back in a separate statement, so two requests both pass the check. Look for an atomic `UPDATE ... WHERE`, a concurrency token, a unique index or a lock.
- **Retries and double runs:** a job, webhook or payment step that may run twice (retry, timeout, two instances) with no idempotency key or "already done" check charges or sends twice.
- **One instance assumed:** `lock`, `SemaphoreSlim`, a static flag, an in-memory cache or a `Timer` that only works while the app runs as a single instance.
- **DI lifetime:** a scoped service (`DbContext`, a typed `HttpClient`, anything holding a request's user) captured by a singleton or a `BackgroundService`. It is shared across requests and threads or used after disposal. Create a scope per unit of work instead. Disposing an injected dependency you did not create breaks the next user.
- **Side effects before commit:** an email, message or event sent before `SaveChanges` or the transaction commits. If the commit fails, the world has heard of a change that never happened. Send after commit, or use an outbox.
- **`CancellationToken` dropped:** accepted by the method but not passed on, so a cancelled request keeps running its queries.
- **EF `Update()` on a detached entity** marks every column modified and overwrites values another request just changed.

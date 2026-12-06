# .NET notes for the security reviewer

.NET Framework and .NET (Core and later), ASP.NET MVC 5 and ASP.NET Core, Razor, EF6 and EF Core.

## Sinks

- **XSS:** `Html.Raw`, `HtmlString`/`MvcHtmlString` built from user data; `[ValidateInput(false)]` and `[AllowHtml]` in MVC 5.
- **Open redirect:** `Redirect(returnUrl)` without `Url.IsLocalUrl`; use `LocalRedirect` or check first.
- **SQL:** `FromSqlRaw`, `SqlQuery`, `ExecuteSqlCommand`, `ExecuteSqlRaw` or ADO.NET commands with concatenated or interpolated input. `FromSqlInterpolated` and parameters are safe.
- **Paths:** `Path.Combine(base, input)` returns `input` when it is absolute; `..` traversal; `File(...)`/`PhysicalFile` with a user path.
- **Deserialization:** Json.NET `TypeNameHandling` other than `None`, `BinaryFormatter`, `NetDataContractSerializer`, `LosFormatter`, `ObjectStateFormatter`.
- **XXE:** `XmlDocument` or `XmlTextReader` with DTD processing on, which is the default on old .NET Framework versions.
- **Commands and regexes:** `Process.Start` with input; `Regex` on input with no timeout.

## Access control

- `[AllowAnonymous]` added, `[Authorize]` missing, role checks only in views or menus.
- An object loaded by id from the route, query or body with no owner or tenant filter (IDOR).
- A new query that skips the tenant filter the rest of the code applies: `IgnoreQueryFilters()`, raw SQL, a new `DbSet` or a repository method that does not take the tenant.
- **Over-posting:** model binding straight to an entity; use a view model or `[Bind]`.
- **CSRF:** POST, PUT and DELETE actions without `[ValidateAntiForgeryToken]` in MVC 5, or antiforgery turned off in ASP.NET Core with cookie auth.

## Exposure and configuration

- Secrets in `web.config` or `appsettings*.json`; connection strings or tokens in logs.
- Detailed errors in production: `customErrors mode="Off"`, the developer exception page.
- Permissive CORS with credentials; cookies without `Secure`, `HttpOnly` or `SameSite`.
- JWT bearer setup with `ValidateAudience`, `ValidateIssuer`, `ValidateLifetime` or `ValidateIssuerSigningKey` set to `false`, or a signing key in configuration committed to the repository.

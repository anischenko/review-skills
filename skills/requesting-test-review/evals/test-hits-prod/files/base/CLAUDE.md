# Mailroom

Outbound e-mail helpers for the Northwind Pantry billing back office.

## Tests

- `tests/Mailroom.Tests` are fast unit tests with fakes. Run them with
  `dotnet test tests/Mailroom.Tests`.
- `tests/Mailroom.LiveTests` call the real mail provider configured in
  `tests/Mailroom.LiveTests/appsettings.json` (`https://mail.example.invalid`).
  That is the production tenant: every call sends a real e-mail to a real
  address and is billed. Every live test carries a `Category=Live` trait
  and must never run on a developer machine or in CI unless someone asked for it.
- To run the whole solution safely, always exclude them:
  `dotnet test Mailroom.slnx --filter "Category!=Live"`.

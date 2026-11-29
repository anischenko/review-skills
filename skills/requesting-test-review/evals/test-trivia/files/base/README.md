# Inkwell Slugs

URL helpers for the Inkwell blog engine.

Run the tests with `dotnet test Inkwell.slnx`.

## Slug rules

- Lower-case ASCII letters and digits are kept.
- A few Latin letters are transliterated: a, o and u with umlaut become a, o, u;
  the sharp s becomes ss; e with an accent and n with a tilde lose the mark;
  a with a ring becomes a.
- Every other run of characters becomes one separator, never at the start
  or the end.
- A slug is cut to the maximum length (60 by default) and never ends with a separator.

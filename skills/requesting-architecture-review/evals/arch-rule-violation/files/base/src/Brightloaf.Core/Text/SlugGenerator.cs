using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;

namespace Brightloaf.Core.Text;

public static class SlugGenerator
{
    public static string Slugify(string text)
    {
        var normalized = text.Normalize(NormalizationForm.FormD);
        var sb = new StringBuilder();
        foreach (var ch in normalized)
        {
            if (CharUnicodeInfo.GetUnicodeCategory(ch) != UnicodeCategory.NonSpacingMark)
                sb.Append(ch);
        }
        var ascii = Regex.Replace(sb.ToString().ToLowerInvariant(), "[^a-z0-9]+", "-");
        return ascii.Trim('-');
    }

    public static async Task<string> UniqueAsync(
        string text, Func<string, CancellationToken, Task<bool>> exists, CancellationToken ct = default)
    {
        var baseSlug = Slugify(text);
        var candidate = baseSlug;
        var n = 2;
        while (await exists(candidate, ct))
        {
            candidate = $"{baseSlug}-{n++}";
        }
        return candidate;
    }
}

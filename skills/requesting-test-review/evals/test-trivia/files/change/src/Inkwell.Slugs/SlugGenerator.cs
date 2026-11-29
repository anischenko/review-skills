using System.Text;

namespace Inkwell.Slugs;

public sealed class SlugGenerator
{
    private static readonly Dictionary<char, string> Transliterations = new()
    {
        ['ä'] = "a",
        ['ö'] = "o",
        ['ü'] = "u",
        ['ß'] = "ss",
        ['é'] = "e",
        ['è'] = "e",
        ['å'] = "a",
        ['ñ'] = "n",
    };

    private readonly SlugOptions _options;

    public SlugGenerator(SlugOptions options)
    {
        _options = options;
    }

    public string Slugify(string title)
    {
        ArgumentNullException.ThrowIfNull(title);

        var builder = new StringBuilder();
        var pendingSeparator = false;

        foreach (var ch in title.ToLowerInvariant())
        {
            string piece;
            if (Transliterations.TryGetValue(ch, out var mapped))
            {
                piece = mapped;
            }
            else if (ch is >= 'a' and <= 'z' || ch is >= '0' and <= '9')
            {
                piece = ch.ToString();
            }
            else
            {
                pendingSeparator = builder.Length > 0;
                continue;
            }

            if (pendingSeparator)
            {
                builder.Append(_options.Separator);
                pendingSeparator = false;
            }

            builder.Append(piece);
        }

        var slug = builder.ToString();
        if (slug.Length > _options.MaxLength)
        {
            slug = slug[.._options.MaxLength].TrimEnd(_options.Separator);
        }

        return slug;
    }
}

namespace Inkwell.Slugs;

public sealed class SlugOptions
{
    public int MaxLength { get; init; } = 60;

    public char Separator { get; init; } = '-';
}

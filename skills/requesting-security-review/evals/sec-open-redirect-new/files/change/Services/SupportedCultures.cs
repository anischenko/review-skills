namespace HarborLearning.Portal.Services;

public static class SupportedCultures
{
    public static readonly string[] All = { "en", "de", "fr", "es" };

    public static bool IsSupported(string? culture)
    {
        return culture != null && Array.IndexOf(All, culture) >= 0;
    }
}

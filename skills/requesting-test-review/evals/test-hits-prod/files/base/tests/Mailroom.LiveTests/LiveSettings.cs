using System.Text.Json;
using Mailroom;

namespace Mailroom.LiveTests;

internal static class LiveSettings
{
    public static MailOptions Load()
    {
        var path = Path.Combine(AppContext.BaseDirectory, "appsettings.json");
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var mail = doc.RootElement.GetProperty("Mail");
        return new MailOptions
        {
            BaseUrl = mail.GetProperty("BaseUrl").GetString()!,
            ApiKey = mail.GetProperty("ApiKey").GetString()!,
        };
    }
}

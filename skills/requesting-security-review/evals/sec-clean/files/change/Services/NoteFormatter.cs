using System.Text.Encodings.Web;

namespace Meadowlark.Journal.Services;

public static class NoteFormatter
{
    public static string ToHtml(string body)
    {
        return HtmlEncoder.Default.Encode(body).Replace("\n", "<br />");
    }
}

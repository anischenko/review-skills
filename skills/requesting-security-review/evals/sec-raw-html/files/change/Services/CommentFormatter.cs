using System.Text.Encodings.Web;

namespace Pinecrest.Support.Web.Services;

public static class CommentFormatter
{
    public static string Excerpt(string body, int maxLength)
    {
        var trimmed = body.Length <= maxLength ? body : body.Substring(0, maxLength) + "...";
        return HtmlEncoder.Default.Encode(trimmed).Replace("\n", "<br />");
    }
}

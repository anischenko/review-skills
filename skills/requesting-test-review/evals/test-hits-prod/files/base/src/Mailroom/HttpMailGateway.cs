using System.Net.Http.Json;

namespace Mailroom;

public sealed class HttpMailGateway : IMailGateway
{
    private readonly HttpClient _http;
    private readonly MailOptions _options;

    public HttpMailGateway(HttpClient http, MailOptions options)
    {
        _http = http;
        _options = options;
    }

    public async Task<bool> SendAsync(OutboundMail mail, CancellationToken cancellationToken = default)
    {
        using var request = new HttpRequestMessage(HttpMethod.Post, _options.BaseUrl + "/v1/send")
        {
            Content = JsonContent.Create(mail),
        };
        request.Headers.Add("X-Api-Key", _options.ApiKey);

        using var response = await _http.SendAsync(request, cancellationToken);
        return response.IsSuccessStatusCode;
    }
}

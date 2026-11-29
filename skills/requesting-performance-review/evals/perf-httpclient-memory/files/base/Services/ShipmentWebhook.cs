using System.Net.Http.Json;

namespace Shop.Api.Services;

public class ShipmentWebhook
{
    private readonly string _url;

    public ShipmentWebhook(IConfiguration config)
    {
        _url = config["Webhooks:ShipmentUrl"] ?? "https://hooks.example.com/shipments";
    }

    public async Task SendAsync(string orderId, string status)
    {
        using var http = new HttpClient();
        await http.PostAsJsonAsync(_url, new { orderId, status });
    }
}

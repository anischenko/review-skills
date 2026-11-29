using System.Collections.Concurrent;
using System.Net.Http.Json;
using Shop.Api.Models;

namespace Shop.Api.Services;

public class TaxRateClient
{
    private static readonly ConcurrentDictionary<string, decimal> Rates = new();

    private readonly string _baseUrl;

    public TaxRateClient(IConfiguration config)
    {
        _baseUrl = config["Tax:BaseUrl"] ?? "https://tax.example.com/";
    }

    public async Task<decimal> GetRateAsync(ShippingAddress address)
    {
        var key = $"{address.Country}|{address.PostalCode}|{address.Street}";
        if (Rates.TryGetValue(key, out var cached))
        {
            return cached;
        }

        using var http = new HttpClient { BaseAddress = new Uri(_baseUrl), Timeout = TimeSpan.FromSeconds(5) };
        var response = await http.GetFromJsonAsync<TaxResponse>(
            $"rates?country={Uri.EscapeDataString(address.Country)}&postal={Uri.EscapeDataString(address.PostalCode)}&street={Uri.EscapeDataString(address.Street)}");
        var rate = response?.Rate ?? 0m;
        Rates[key] = rate;
        return rate;
    }

    private record TaxResponse(decimal Rate);
}

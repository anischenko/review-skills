using System.Collections.Concurrent;
using System.Globalization;

namespace Shop.Api.Services;

public static class MoneyFormatter
{
    private static readonly Dictionary<string, string> SupportedCurrencies = new()
    {
        ["EUR"] = "de-DE",
        ["GBP"] = "en-GB",
        ["USD"] = "en-US",
        ["PLN"] = "pl-PL"
    };

    private static readonly ConcurrentDictionary<string, CultureInfo> Cultures = new();

    public static string Format(decimal amount, string currency)
    {
        if (!SupportedCurrencies.TryGetValue(currency, out var cultureName))
        {
            return amount.ToString("0.00", CultureInfo.InvariantCulture) + " " + currency;
        }

        var culture = Cultures.GetOrAdd(currency, _ => CultureInfo.GetCultureInfo(cultureName));
        return amount.ToString("N2", culture) + " " + currency;
    }
}

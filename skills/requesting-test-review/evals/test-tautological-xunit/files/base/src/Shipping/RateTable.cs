namespace Parcelo.Shipping;

public static class RateTable
{
    private static readonly Dictionary<string, (decimal BaseFee, decimal PerKg)> Zones = new()
    {
        ["DOMESTIC"] = (3.50m, 0.90m),
        ["EU"] = (6.00m, 1.60m),
        ["WORLD"] = (11.00m, 3.40m),
    };

    public static decimal BaseFee(string zone) => Zones[zone].BaseFee;

    public static decimal PerKg(string zone) => Zones[zone].PerKg;
}

namespace Parcelo.Shipping;

public static class QuoteCalculator
{
    private const decimal VolumetricDivisor = 5000m;
    private const decimal RemoteSurcharge = 1.15m;

    public static decimal ChargeableKg(Parcel parcel)
    {
        var volumetric = parcel.VolumeCm3 / VolumetricDivisor;
        var raw = Math.Max(parcel.WeightKg, volumetric);
        return Math.Round(raw * 2m, MidpointRounding.AwayFromZero) / 2m;
    }

    public static decimal Quote(Parcel parcel, string zone)
    {
        var price = RateTable.BaseFee(zone) + ChargeableKg(parcel) * RateTable.PerKg(zone);
        if (parcel.IsRemoteArea)
        {
            price *= RemoteSurcharge;
        }

        return Math.Round(price, 2, MidpointRounding.AwayFromZero);
    }
}

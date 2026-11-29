using Parcelo.Shipping;

namespace Parcelo.Shipping.Tests;

public class QuoteCalculatorTests
{
    [Theory]
    [InlineData(1.0, 10, 10, 10, "DOMESTIC")]
    [InlineData(2.3, 20, 20, 20, "EU")]
    [InlineData(7.8, 30, 40, 50, "WORLD")]
    public void Quote_is_base_fee_plus_chargeable_weight_times_rate(
        double weight, int length, int width, int height, string zone)
    {
        var parcel = new Parcel((decimal)weight, length, width, height);

        var expected = RateTable.BaseFee(zone) + QuoteCalculator.ChargeableKg(parcel) * RateTable.PerKg(zone);

        Assert.Equal(Math.Round(expected, 2), QuoteCalculator.Quote(parcel, zone));
    }

    [Theory]
    [InlineData(0.3, 10, 10, 10)]
    [InlineData(1.2, 10, 10, 10)]
    [InlineData(2.0, 40, 30, 30)]
    [InlineData(0.5, 50, 40, 30)]
    public void Chargeable_weight_is_the_larger_of_actual_and_volumetric(
        double weight, int length, int width, int height)
    {
        var parcel = new Parcel((decimal)weight, length, width, height);
        var volumetric = length * width * height / 5000m;
        var expected = Math.Round(Math.Max((decimal)weight, volumetric) * 2m, MidpointRounding.AwayFromZero) / 2m;

        Assert.Equal(expected, QuoteCalculator.ChargeableKg(parcel));
    }

    [Fact]
    public void Remote_area_adds_fifteen_percent_to_the_whole_price()
    {
        var local = new Parcel(1.0m, 10, 10, 10);
        var remote = local with { IsRemoteArea = true };

        Assert.Equal(7.60m, QuoteCalculator.Quote(local, "EU"));
        Assert.Equal(8.74m, QuoteCalculator.Quote(remote, "EU"));
    }

    [Fact]
    public void Exact_half_kilo_parcel_is_not_rounded_up_further()
    {
        var parcel = new Parcel(1.5m, 10, 10, 10);

        Assert.Equal(1.5m, QuoteCalculator.ChargeableKg(parcel));
        Assert.Equal(8.40m, QuoteCalculator.Quote(parcel, "EU"));
    }
}

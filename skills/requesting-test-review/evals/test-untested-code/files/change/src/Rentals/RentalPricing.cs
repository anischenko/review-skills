namespace Rentals;

public sealed record RentalRequest(BikeKind Kind, DateOnly Start, int Days, bool LoyaltyMember);

public static class RentalPricing
{
    private const decimal PeakMarkup = 1.20m;
    private const decimal WeeklyDiscount = 0.85m;
    private const decimal LoyaltyRate = 0.05m;
    private const decimal LoyaltyCap = 10.00m;

    public static decimal DailyRate(BikeKind kind) => kind switch
    {
        BikeKind.Standard => 18.00m,
        BikeKind.Electric => 35.00m,
        BikeKind.Cargo => 42.00m,
        _ => throw new ArgumentOutOfRangeException(nameof(kind)),
    };

    public static bool IsPeak(DateOnly day) => day.Month is 7 or 8;

    public static decimal Quote(RentalRequest request)
    {
        if (request.Days < 1)
        {
            throw new ArgumentOutOfRangeException(nameof(request), "A rental lasts at least one day.");
        }

        var rate = DailyRate(request.Kind);
        var total = 0m;
        for (var i = 0; i < request.Days; i++)
        {
            var day = request.Start.AddDays(i);
            total += IsPeak(day) ? rate * PeakMarkup : rate;
        }

        if (request.Days >= 7)
        {
            total *= WeeklyDiscount;
        }

        if (request.LoyaltyMember)
        {
            total -= Math.Min(total * LoyaltyRate, LoyaltyCap);
        }

        return Math.Round(total, 2, MidpointRounding.AwayFromZero);
    }

    public static decimal CancellationRefund(decimal price, DateTime startsAt, DateTime cancelledAt)
    {
        var hoursBefore = (startsAt - cancelledAt).TotalHours;
        if (hoursBefore >= 48)
        {
            return price;
        }

        if (hoursBefore >= 24)
        {
            return Math.Round(price / 2m, 2, MidpointRounding.AwayFromZero);
        }

        return 0m;
    }
}

namespace Rentals;

public static class LateFeeCalculator
{
    public static decimal Fee(DateTime dueAt, DateTime returnedAt)
    {
        var lateHours = (returnedAt - dueAt).TotalHours;
        if (lateHours <= 0)
        {
            return 0m;
        }

        return Math.Ceiling((decimal)lateHours) * 4m;
    }
}

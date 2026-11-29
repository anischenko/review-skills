namespace Payments.Reports;

public class LegacyRevenueReport
{
    public double MonthlyRevenue(IEnumerable<double> orderTotals)
    {
        double sum = 0;
        foreach (var total in orderTotals)
        {
            sum += total;
        }

        return Math.Round(sum, 2);
    }
}

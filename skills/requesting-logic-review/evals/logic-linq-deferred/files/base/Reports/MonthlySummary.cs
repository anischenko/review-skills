using ShopReports.Models;

namespace ShopReports.Reports;

public static class MonthlySummary
{
    public static decimal AverageOrderValue(IReadOnlyCollection<Order> orders)
    {
        return orders.Sum(o => o.Total) / orders.Count;
    }
}

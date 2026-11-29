using System.Globalization;
using Loyalty.Points;
using Loyalty.Models;

namespace Loyalty.Orders;

public static class ReceiptFormatter
{
    public static string Format(Order order, Customer customer)
    {
        var points = LoyaltyCalculator.PointsFor(order.Total, customer.Tier);
        var paid = order.PaidUtc?.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture) ?? "unpaid";
        return $"Order {order.Number}\nTotal {order.Total.ToString("0.00", CultureInfo.InvariantCulture)}\nPaid {paid} UTC\nPoints earned {points}";
    }
}

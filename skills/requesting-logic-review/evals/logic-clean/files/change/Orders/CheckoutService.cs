using Loyalty.Points;
using Loyalty.Models;

namespace Loyalty.Orders;

public record CheckoutResult(string OrderNumber, int PointsEarned);

public class CheckoutService
{
    public CheckoutResult Complete(Order order, Customer customer)
    {
        var points = LoyaltyCalculator.PointsFor(order.Total, customer.Tier);
        customer.Points += points;
        customer.PointsExpireUtc = DateTime.UtcNow.AddMonths(12);
        order.Status = "Paid";
        order.PaidUtc = DateTime.UtcNow;
        return new CheckoutResult(order.Number, points);
    }
}

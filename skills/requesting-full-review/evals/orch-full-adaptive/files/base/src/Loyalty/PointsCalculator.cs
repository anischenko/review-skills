namespace Loyalty;

public sealed class PointsCalculator
{
    public int Calculate(OrderSummary order)
    {
        if (order.Total <= 0m)
        {
            return 0;
        }

        return (int)Math.Floor(order.Total);
    }
}

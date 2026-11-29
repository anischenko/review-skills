using Loyalty.Models;

namespace Loyalty.Jobs;

public static class ExpiryJob
{
    public static void Run(IEnumerable<Customer> customers)
    {
        foreach (var customer in customers)
        {
            if (customer.PointsExpireUtc < DateTime.Now)
            {
                customer.Points = 0;
            }
        }
    }
}

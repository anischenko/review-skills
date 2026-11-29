using System.Net.Mail;

namespace Brightloaf.Core.Orders;

public class OrderService
{
    private readonly IOrderRepository _orders;

    public OrderService(IOrderRepository orders) => _orders = orders;

    public async Task<Order> PlaceAsync(string email, decimal total, CancellationToken ct = default)
    {
        var order = new Order
        {
            CustomerEmail = email,
            Total = total,
            Status = OrderStatus.Pending,
            CreatedUtc = DateTime.UtcNow,
        };
        await _orders.AddAsync(order, ct);
        await _orders.SaveAsync(ct);

        using var smtp = new SmtpClient("smtp.example.invalid");
        smtp.Send("orders@example.invalid", email, "Your Brightloaf order", $"Order {order.Id} received.");
        return order;
    }

    public async Task CancelAsync(int id, CancellationToken ct = default)
    {
        var order = await _orders.GetAsync(id, ct) ?? throw new KeyNotFoundException();
        order.Status = OrderStatus.Cancelled;
        await _orders.SaveAsync(ct);
    }
}

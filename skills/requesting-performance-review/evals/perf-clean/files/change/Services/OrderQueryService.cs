using Microsoft.EntityFrameworkCore;

namespace ShopOrders.Services;

public record OrderLineView(string Product, int Quantity, decimal Total);

public record OrderView(int Id, DateTime CreatedUtc, List<OrderLineView> Lines, decimal Total);

public class OrderQueryService
{
    private readonly OrdersDb _db;

    public OrderQueryService(OrdersDb db)
    {
        _db = db;
    }

    public async Task<List<OrderView>> GetPageAsync(int customerId, int page, int pageSize, CancellationToken ct)
    {
        pageSize = Math.Clamp(pageSize, 1, 50);
        var skip = (Math.Max(page, 1) - 1) * pageSize;

        var orders = await _db.Orders
            .AsNoTracking()
            .Where(o => o.CustomerId == customerId)
            .OrderByDescending(o => o.CreatedUtc)
            .Skip(skip)
            .Take(pageSize)
            .Include(o => o.Lines)
            .AsSplitQuery()
            .ToListAsync(ct);

        var productIds = orders
            .SelectMany(o => o.Lines)
            .Select(l => l.ProductId)
            .Distinct()
            .ToList();
        var names = await _db.Products
            .AsNoTracking()
            .Where(p => productIds.Contains(p.Id))
            .ToDictionaryAsync(p => p.Id, p => p.Name, ct);

        var result = new List<OrderView>(orders.Count);
        foreach (var order in orders)
        {
            var lines = new List<OrderLineView>(order.Lines.Count);
            foreach (var line in order.Lines.Take(DiscountRules.MaxLinesPerOrder))
            {
                var percent = DiscountRules.PercentFor(line.Quantity);
                var total = Math.Round(line.UnitPrice * line.Quantity * (1m - percent), 2);
                names.TryGetValue(line.ProductId, out var name);
                lines.Add(new OrderLineView(name ?? "unknown", line.Quantity, total));
            }
            result.Add(new OrderView(order.Id, order.CreatedUtc, lines, lines.Sum(l => l.Total)));
        }
        return result;
    }
}

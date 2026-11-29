using Microsoft.EntityFrameworkCore;

namespace ShopOrders.Services;

public class LegacyExport
{
    private readonly OrdersDb _db;

    public LegacyExport(OrdersDb db)
    {
        _db = db;
    }

    public async Task<int> CountLinesAsync(DateTime from, DateTime to)
    {
        var orders = await _db.Orders.Where(o => o.CreatedUtc >= from && o.CreatedUtc < to).ToListAsync();
        var total = 0;
        foreach (var order in orders)
        {
            var lines = await _db.OrderLines.Where(l => l.OrderId == order.Id).ToListAsync();
            total += lines.Count;
        }
        return total;
    }
}

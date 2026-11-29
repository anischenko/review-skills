using Microsoft.EntityFrameworkCore;
using Shop.Core.Abstractions;
using Shop.Core.Models;

namespace Shop.Data;

public class OrderRepository : IOrderRepository
{
    private readonly ShopDbContext _db;

    public OrderRepository(ShopDbContext db) => _db = db;

    public async Task<IReadOnlyList<int>> ListIdsForCustomerAsync(int customerId) =>
        await _db.Orders.Where(o => o.CustomerId == customerId).Select(o => o.Id).ToListAsync();

    public Task<Order?> GetAsync(int id) => _db.Orders.AsNoTracking().FirstOrDefaultAsync(o => o.Id == id);
}

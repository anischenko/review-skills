using Brightloaf.Core.Carts;
using Microsoft.EntityFrameworkCore;

namespace Brightloaf.Data;

public class CartRepository : ICartRepository
{
    private readonly ShopDbContext _db;

    public CartRepository(ShopDbContext db) => _db = db;

    public Task<int> DeleteAbandonedAsync(DateTime cutoffUtc, CancellationToken ct = default)
        => _db.Carts.Where(c => c.UpdatedUtc < cutoffUtc).ExecuteDeleteAsync(ct);
}

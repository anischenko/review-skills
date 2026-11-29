using Brightloaf.Core.Wishlists;
using Microsoft.EntityFrameworkCore;

namespace Brightloaf.Data;

public class WishlistRepository : IWishlistRepository
{
    private readonly ShopDbContext _db;

    public WishlistRepository(ShopDbContext db) => _db = db;

    public async Task<IReadOnlyList<int>> ListProductIdsAsync(string customerEmail, CancellationToken ct = default)
        => await _db.Wishlist.AsNoTracking()
            .Where(w => w.CustomerEmail == customerEmail)
            .Select(w => w.ProductId)
            .ToListAsync(ct);

    public async Task AddAsync(string customerEmail, int productId, CancellationToken ct = default)
    {
        _db.Wishlist.Add(new WishlistRow { CustomerEmail = customerEmail, ProductId = productId });
        await _db.SaveChangesAsync(ct);
    }
}

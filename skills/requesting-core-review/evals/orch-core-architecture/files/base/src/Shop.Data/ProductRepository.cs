using Microsoft.EntityFrameworkCore;
using Shop.Core.Abstractions;
using Shop.Core.Models;

namespace Shop.Data;

public class ProductRepository : IProductRepository
{
    private readonly ShopDbContext _db;

    public ProductRepository(ShopDbContext db) => _db = db;

    public async Task<IReadOnlyList<Product>> ListAsync() =>
        await _db.Products.AsNoTracking().OrderBy(p => p.Name).ToListAsync();
}

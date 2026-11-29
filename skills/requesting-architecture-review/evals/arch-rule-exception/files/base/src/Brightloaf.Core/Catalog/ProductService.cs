using Brightloaf.Core.Caching;
using Brightloaf.Core.Text;

namespace Brightloaf.Core.Catalog;

public class ProductService
{
    private readonly IProductRepository _products;
    private readonly ICacheStore _cache;

    public ProductService(IProductRepository products, ICacheStore cache)
    {
        _products = products;
        _cache = cache;
    }

    public async Task<Product> CreateAsync(string name, decimal price, CancellationToken ct = default)
    {
        var slug = await SlugGenerator.UniqueAsync(name, _products.SlugExistsAsync, ct);
        var product = new Product { Name = name, Slug = slug, Price = price };
        await _products.AddAsync(product, ct);
        _cache.Remove("products:featured");
        return product;
    }

    public Task<Product?> GetBySlugAsync(string slug, CancellationToken ct = default)
        => _products.GetBySlugAsync(slug, ct);

    public Task<IReadOnlyList<Product>> GetFeaturedAsync(CancellationToken ct = default)
        => _cache.GetOrCreateAsync("products:featured", TimeSpan.FromMinutes(10),
            () => _products.ListFeaturedAsync(ct));
}

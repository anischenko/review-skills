using Brightloaf.Core.Caching;
using Brightloaf.Core.Text;

namespace Brightloaf.Core.Catalog;

public class ProductService
{
    private readonly IProductRepository _products;
    private readonly ICacheStore _cache;
    private readonly ProductViewCache _views;

    public ProductService(IProductRepository products, ICacheStore cache, ProductViewCache views)
    {
        _products = products;
        _cache = cache;
        _views = views;
    }

    public async Task<Product> CreateAsync(string name, decimal price, CancellationToken ct = default)
    {
        var slug = await SlugGenerator.UniqueAsync(name, _products.SlugExistsAsync, ct);
        var product = new Product { Name = name, Slug = slug, Price = price };
        await _products.AddAsync(product, ct);
        _cache.Remove("products:featured");
        return product;
    }

    public async Task<Product?> GetBySlugAsync(string slug, CancellationToken ct = default)
    {
        var product = await _products.GetBySlugAsync(slug, ct);
        if (product is not null) _views.Record(product.Slug);
        return product;
    }

    public Task<IReadOnlyList<Product>> GetFeaturedAsync(CancellationToken ct = default)
        => _cache.GetOrCreateAsync("products:featured", TimeSpan.FromMinutes(10),
            () => _products.ListFeaturedAsync(ct));

    public IReadOnlyList<string> GetPopularSlugs(int count) => _views.Top(count);
}

namespace Downloads.Services;

public record Product(string Slug, string Name, decimal Price, int Stock);

public class ProductCatalog
{
    private readonly List<Product> _products =
    [
        new("studio-suite", "Studio Suite", 49.90m, 5),
        new("sample-pack", "Sample Pack Vol. 1", 12.50m, 20),
    ];

    public Task<Product?> FindAsync(string slug)
    {
        return Task.FromResult(_products.FirstOrDefault(p => p.Slug == slug));
    }
}

namespace Brightloaf.Core.Wishlists;

public interface IWishlistRepository
{
    Task<IReadOnlyList<int>> ListProductIdsAsync(string customerEmail, CancellationToken ct = default);
    Task AddAsync(string customerEmail, int productId, CancellationToken ct = default);
}

public class WishlistService
{
    private readonly IWishlistRepository _wishlists;

    public WishlistService(IWishlistRepository wishlists) => _wishlists = wishlists;

    public Task<IReadOnlyList<int>> GetAsync(string customerEmail, CancellationToken ct = default)
        => _wishlists.ListProductIdsAsync(customerEmail, ct);

    public Task AddAsync(string customerEmail, int productId, CancellationToken ct = default)
        => _wishlists.AddAsync(customerEmail, productId, ct);
}

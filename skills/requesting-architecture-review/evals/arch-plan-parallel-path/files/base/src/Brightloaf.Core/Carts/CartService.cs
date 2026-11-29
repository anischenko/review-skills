namespace Brightloaf.Core.Carts;

public interface ICartRepository
{
    Task<int> DeleteAbandonedAsync(DateTime cutoffUtc, CancellationToken ct = default);
}

public class CartService
{
    private readonly ICartRepository _carts;

    public CartService(ICartRepository carts) => _carts = carts;

    public Task<int> PurgeAbandonedAsync(TimeSpan olderThan, CancellationToken ct = default)
        => _carts.DeleteAbandonedAsync(DateTime.UtcNow - olderThan, ct);
}

using Brewline.Cart;

namespace Brewline.Cart.Tests;

public sealed class InMemoryRedemptionStore : IRedemptionStore
{
    private readonly HashSet<(string CustomerId, string Code)> _used = new();

    public bool HasRedeemed(string customerId, string code) => _used.Contains((customerId, code));

    public void Record(string customerId, string code) => _used.Add((customerId, code));
}

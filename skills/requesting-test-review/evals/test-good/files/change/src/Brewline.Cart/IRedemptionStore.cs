namespace Brewline.Cart;

public interface IRedemptionStore
{
    bool HasRedeemed(string customerId, string code);

    void Record(string customerId, string code);
}

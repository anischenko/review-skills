using Shop.Core.Models;

namespace Shop.Core.Abstractions;

public interface IOrderRepository
{
    Task<IReadOnlyList<int>> ListIdsForCustomerAsync(int customerId);
    Task<Order?> GetAsync(int id);
}

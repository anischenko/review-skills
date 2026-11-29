using Shop.Core.Abstractions;
using Shop.Core.Models;

namespace Shop.Core.Services;

public class OrderHistoryService
{
    private readonly IOrderRepository _orders;

    public OrderHistoryService(IOrderRepository orders) => _orders = orders;

    public async Task<IReadOnlyList<Order>> ForCustomerAsync(int customerId)
    {
        var ids = await _orders.ListIdsForCustomerAsync(customerId);
        var result = new List<Order>();
        foreach (var id in ids)
        {
            var order = await _orders.GetAsync(id);
            if (order is not null)
            {
                result.Add(order);
            }
        }

        return result;
    }
}

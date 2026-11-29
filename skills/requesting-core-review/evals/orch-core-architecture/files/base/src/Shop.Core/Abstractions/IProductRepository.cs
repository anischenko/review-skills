using Shop.Core.Models;

namespace Shop.Core.Abstractions;

public interface IProductRepository
{
    Task<IReadOnlyList<Product>> ListAsync();
}

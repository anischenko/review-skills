using Brightloaf.Core.Carts;
using Brightloaf.Core.Catalog;
using Brightloaf.Core.Orders;
using Brightloaf.Core.Wishlists;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;

namespace Brightloaf.Data;

public static class ServiceCollectionExtensions
{
    public static IServiceCollection AddShopData(this IServiceCollection services, string connectionString)
    {
        services.AddDbContext<ShopDbContext>(o => o.UseSqlServer(connectionString));
        services.AddScoped<IProductRepository, ProductRepository>();
        services.AddScoped<IOrderRepository, OrderRepository>();
        services.AddScoped<ICartRepository, CartRepository>();
        services.AddScoped<IWishlistRepository, WishlistRepository>();
        return services;
    }
}

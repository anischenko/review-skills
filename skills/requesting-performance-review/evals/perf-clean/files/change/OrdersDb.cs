using Microsoft.EntityFrameworkCore;

namespace ShopOrders;

public class OrdersDb : DbContext
{
    public OrdersDb(DbContextOptions<OrdersDb> options) : base(options)
    {
    }

    public DbSet<Product> Products => Set<Product>();
    public DbSet<Order> Orders => Set<Order>();
    public DbSet<OrderLine> OrderLines => Set<OrderLine>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<OrderLine>().HasIndex(l => l.OrderId);
        modelBuilder.Entity<Order>().HasIndex(o => new { o.CustomerId, o.CreatedUtc });
    }
}

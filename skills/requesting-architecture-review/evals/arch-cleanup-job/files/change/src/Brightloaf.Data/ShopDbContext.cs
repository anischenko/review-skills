using Brightloaf.Core.Catalog;
using Brightloaf.Core.Orders;
using Microsoft.EntityFrameworkCore;

namespace Brightloaf.Data;

public class ShopDbContext : DbContext
{
    public ShopDbContext(DbContextOptions<ShopDbContext> options) : base(options) { }

    public DbSet<Product> Products => Set<Product>();
    public DbSet<Order> Orders => Set<Order>();
    public DbSet<CartRow> Carts => Set<CartRow>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Product>().HasIndex(p => p.Slug).IsUnique();
        modelBuilder.Entity<Order>().Property(o => o.Total).HasPrecision(18, 2);
        modelBuilder.Entity<Order>().HasIndex(o => new { o.Status, o.CreatedUtc });
    }
}

public class CartRow
{
    public int Id { get; set; }
    public string SessionId { get; set; } = "";
    public DateTime UpdatedUtc { get; set; }
}

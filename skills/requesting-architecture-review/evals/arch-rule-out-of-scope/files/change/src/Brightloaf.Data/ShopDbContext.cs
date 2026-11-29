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
    public DbSet<WishlistRow> Wishlist => Set<WishlistRow>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Product>().HasIndex(p => p.Slug).IsUnique();
        modelBuilder.Entity<Order>().Property(o => o.Total).HasPrecision(18, 2);
    }
}

public class CartRow
{
    public int Id { get; set; }
    public string SessionId { get; set; } = "";
    public DateTime UpdatedUtc { get; set; }
}

public class WishlistRow
{
    public int Id { get; set; }
    public string CustomerEmail { get; set; } = "";
    public int ProductId { get; set; }
}

using Microsoft.EntityFrameworkCore;
using Payments.Domain;

namespace Payments.Data;

public class PaymentsDbContext : DbContext
{
    public PaymentsDbContext(DbContextOptions<PaymentsDbContext> options) : base(options)
    {
    }

    public DbSet<Order> Orders => Set<Order>();
    public DbSet<Refund> Refunds => Set<Refund>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Order>().Property(o => o.RowVersion).IsRowVersion();
        modelBuilder.Entity<Refund>().HasIndex(r => r.OrderId);
    }
}

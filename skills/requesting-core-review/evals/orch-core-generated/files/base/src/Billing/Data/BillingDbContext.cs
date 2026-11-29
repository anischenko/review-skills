using Billing.Domain;
using Microsoft.EntityFrameworkCore;

namespace Billing.Data;

public class BillingDbContext : DbContext
{
    public BillingDbContext(DbContextOptions<BillingDbContext> options) : base(options)
    {
    }

    public DbSet<Customer> Customers => Set<Customer>();
    public DbSet<Invoice> Invoices => Set<Invoice>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Invoice>().Property(i => i.Total).HasPrecision(18, 2);
        modelBuilder.Entity<Invoice>().Property(i => i.PaidAmount).HasPrecision(18, 2);
        modelBuilder.Entity<Invoice>().HasIndex(i => new { i.IsClosed, i.DueDate });
    }
}

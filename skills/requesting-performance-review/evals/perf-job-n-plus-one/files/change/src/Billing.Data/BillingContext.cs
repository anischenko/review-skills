using System.Data.Entity;

namespace Billing.Data
{
    public class BillingContext : DbContext
    {
        public BillingContext() : base("name=BillingDb")
        {
        }

        public DbSet<Customer> Customers { get; set; }
        public DbSet<Account> Accounts { get; set; }
        public DbSet<LedgerEntry> LedgerEntries { get; set; }
        public DbSet<InterestRate> InterestRates { get; set; }
        public DbSet<InterestPosting> InterestPostings { get; set; }

        protected override void OnModelCreating(DbModelBuilder modelBuilder)
        {
            modelBuilder.Entity<LedgerEntry>().HasIndex(e => e.AccountId);
            modelBuilder.Entity<Account>().HasIndex(a => a.CustomerId);
        }
    }
}

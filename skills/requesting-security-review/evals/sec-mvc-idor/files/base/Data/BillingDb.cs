using System.Data.Entity;
using Brightleaf.Billing.Web.Models;

namespace Brightleaf.Billing.Web.Data
{
    public class BillingDb : DbContext
    {
        public BillingDb() : base("name=BillingDb")
        {
        }

        public DbSet<Invoice> Invoices { get; set; }
    }
}

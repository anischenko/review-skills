using System.Data.Entity.Migrations;
using Brightleaf.Billing.Web.Data;

namespace Brightleaf.Billing.Web.Migrations
{
    internal sealed class Configuration : DbMigrationsConfiguration<BillingDb>
    {
        public Configuration()
        {
            AutomaticMigrationsEnabled = false;
        }
    }
}

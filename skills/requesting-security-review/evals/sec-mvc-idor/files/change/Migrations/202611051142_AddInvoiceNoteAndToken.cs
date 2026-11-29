namespace Brightleaf.Billing.Web.Migrations
{
    using System.Data.Entity.Migrations;

    public partial class AddInvoiceNoteAndToken : DbMigration
    {
        public override void Up()
        {
            AddColumn("dbo.Invoices", "Note", c => c.String(maxLength: 500));
            AddColumn("dbo.Invoices", "StatusToken", c => c.String(maxLength: 64));
            CreateIndex("dbo.Invoices", "StatusToken");
        }

        public override void Down()
        {
            DropIndex("dbo.Invoices", new[] { "StatusToken" });
            DropColumn("dbo.Invoices", "StatusToken");
            DropColumn("dbo.Invoices", "Note");
        }
    }
}

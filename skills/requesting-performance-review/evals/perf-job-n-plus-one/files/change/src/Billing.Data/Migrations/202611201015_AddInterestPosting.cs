namespace Billing.Data.Migrations
{
    using System.Data.Entity.Migrations;

    public partial class AddInterestPosting : DbMigration
    {
        public override void Up()
        {
            CreateTable(
                "dbo.InterestPostings",
                c => new
                    {
                        Id = c.Long(nullable: false, identity: true),
                        AccountId = c.Int(nullable: false),
                        AsOf = c.DateTime(nullable: false),
                        Amount = c.Decimal(nullable: false, precision: 18, scale: 2),
                    })
                .PrimaryKey(t => t.Id);
        }

        public override void Down()
        {
            DropTable("dbo.InterestPostings");
        }
    }
}

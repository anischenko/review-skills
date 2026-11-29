namespace Harbourline.Tracking.Migrations
{
    using System.Data.Entity.Migrations;

    public partial class AddCarrierCode : DbMigration
    {
        public override void Up()
        {
            AddColumn("dbo.Shipments", "CarrierCode", c => c.String(maxLength: 8));
        }

        public override void Down()
        {
            DropColumn("dbo.Shipments", "CarrierCode");
        }
    }
}

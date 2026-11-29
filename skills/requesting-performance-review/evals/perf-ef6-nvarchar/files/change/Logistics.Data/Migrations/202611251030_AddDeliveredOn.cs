namespace Logistics.Data.Migrations
{
    using System.Data.Entity.Migrations;

    public partial class AddDeliveredOn : DbMigration
    {
        public override void Up()
        {
            AddColumn("dbo.Shipments", "DeliveredOn", c => c.DateTime(precision: 7, storeType: "datetime2"));
        }

        public override void Down()
        {
            DropColumn("dbo.Shipments", "DeliveredOn");
        }
    }
}

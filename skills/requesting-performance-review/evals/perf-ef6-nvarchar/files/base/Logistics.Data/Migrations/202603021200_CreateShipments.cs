namespace Logistics.Data.Migrations
{
    using System.Data.Entity.Migrations;

    public partial class CreateShipments : DbMigration
    {
        public override void Up()
        {
            Sql(@"
CREATE TABLE dbo.Shipments (
    Id BIGINT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Shipments PRIMARY KEY,
    TrackingNumber VARCHAR(24) NOT NULL,
    CarrierCode NVARCHAR(8) NOT NULL,
    Status NVARCHAR(16) NULL,
    CreatedOn DATETIME2 NOT NULL
);
CREATE UNIQUE INDEX IX_Shipments_TrackingNumber ON dbo.Shipments (TrackingNumber);
CREATE TABLE dbo.Carriers (
    Id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Carriers PRIMARY KEY,
    Code NVARCHAR(8) NOT NULL,
    Name NVARCHAR(80) NOT NULL
);
CREATE UNIQUE INDEX IX_Carriers_Code ON dbo.Carriers (Code);");
        }

        public override void Down()
        {
            DropTable("dbo.Carriers");
            DropTable("dbo.Shipments");
        }
    }
}

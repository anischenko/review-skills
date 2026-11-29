using Microsoft.EntityFrameworkCore.Migrations;

namespace ShopOrders.Migrations;

public partial class AddOrderCustomerIndex : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateIndex(
            name: "IX_Orders_CustomerId_CreatedUtc",
            table: "Orders",
            columns: new[] { "CustomerId", "CreatedUtc" });
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropIndex(name: "IX_Orders_CustomerId_CreatedUtc", table: "Orders");
    }
}

using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace Brightloaf.Data.Migrations
{
    public partial class AddOrderStatusIndex : Migration
    {
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateIndex(
                name: "IX_Orders_Status_CreatedUtc",
                table: "Orders",
                columns: new[] { "Status", "CreatedUtc" });
        }

        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropIndex(
                name: "IX_Orders_Status_CreatedUtc",
                table: "Orders");
        }
    }
}

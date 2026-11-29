using Microsoft.EntityFrameworkCore.Migrations;

namespace Shop.Data.Migrations;

public partial class AddReorderSettings : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.AddColumn<int>(name: "TargetLevel", table: "Products", nullable: false, defaultValue: 0);
        migrationBuilder.AddColumn<int>(name: "PackSize", table: "Products", nullable: false, defaultValue: 0);
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropColumn(name: "PackSize", table: "Products");
        migrationBuilder.DropColumn(name: "TargetLevel", table: "Products");
    }
}

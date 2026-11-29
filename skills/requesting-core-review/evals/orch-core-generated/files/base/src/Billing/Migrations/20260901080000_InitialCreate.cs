using Microsoft.EntityFrameworkCore.Migrations;

namespace Billing.Migrations;

public partial class InitialCreate : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Customers",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false).Annotation("SqlServer:Identity", "1, 1"),
                Name = table.Column<string>(nullable: false),
                Email = table.Column<string>(nullable: false)
            },
            constraints: table => table.PrimaryKey("PK_Customers", x => x.Id));

        migrationBuilder.CreateTable(
            name: "Invoices",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false).Annotation("SqlServer:Identity", "1, 1"),
                CustomerId = table.Column<int>(nullable: false),
                DueDate = table.Column<DateTime>(nullable: false),
                Total = table.Column<decimal>(precision: 18, scale: 2, nullable: false),
                PaidAmount = table.Column<decimal>(precision: 18, scale: 2, nullable: false),
                IsClosed = table.Column<bool>(nullable: false)
            },
            constraints: table => table.PrimaryKey("PK_Invoices", x => x.Id));
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropTable(name: "Invoices");
        migrationBuilder.DropTable(name: "Customers");
    }
}

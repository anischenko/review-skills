using Microsoft.EntityFrameworkCore.Migrations;

namespace Billing.Migrations;

public partial class AddInvoiceLateFee : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.AddColumn<decimal>(
            name: "LateFee",
            table: "Invoices",
            type: "decimal(18,2)",
            precision: 18,
            scale: 2,
            nullable: false,
            defaultValue: 0m);
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropColumn(name: "LateFee", table: "Invoices");
    }
}

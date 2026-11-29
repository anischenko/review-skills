using Microsoft.EntityFrameworkCore.Migrations;

namespace Payments.Migrations;

public partial class InitialCreate : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Orders",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false).Annotation("SqlServer:Identity", "1, 1"),
                CustomerRef = table.Column<string>(nullable: false),
                PaidCents = table.Column<long>(nullable: false),
                RefundedCents = table.Column<long>(nullable: false),
                PeriodStart = table.Column<DateTime>(nullable: false),
                PeriodDays = table.Column<int>(nullable: false),
                RowVersion = table.Column<byte[]>(rowVersion: true, nullable: false)
            },
            constraints: table => table.PrimaryKey("PK_Orders", x => x.Id));
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropTable(name: "Orders");
    }
}

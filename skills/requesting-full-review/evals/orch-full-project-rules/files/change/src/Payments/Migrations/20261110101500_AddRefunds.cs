using Microsoft.EntityFrameworkCore.Migrations;

namespace Payments.Migrations;

public partial class AddRefunds : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Refunds",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false).Annotation("SqlServer:Identity", "1, 1"),
                OrderId = table.Column<int>(nullable: false),
                AmountCents = table.Column<long>(nullable: false),
                Reason = table.Column<string>(maxLength: 200, nullable: false),
                IssuedBy = table.Column<string>(nullable: false),
                IssuedAt = table.Column<DateTime>(nullable: false)
            },
            constraints: table => table.PrimaryKey("PK_Refunds", x => x.Id));

        migrationBuilder.CreateIndex(name: "IX_Refunds_OrderId", table: "Refunds", column: "OrderId");
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropTable(name: "Refunds");
    }
}

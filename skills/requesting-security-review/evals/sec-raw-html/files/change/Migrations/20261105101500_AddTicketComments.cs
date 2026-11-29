using System;
using Microsoft.EntityFrameworkCore.Migrations;

namespace Pinecrest.Support.Web.Migrations;

public partial class AddTicketComments : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Comments",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false).Annotation("Sqlite:Autoincrement", true),
                TicketId = table.Column<int>(nullable: false),
                AuthorName = table.Column<string>(maxLength: 100, nullable: false),
                Body = table.Column<string>(maxLength: 4000, nullable: false),
                PostedAt = table.Column<DateTime>(nullable: false)
            },
            constraints: table =>
            {
                table.PrimaryKey("PK_Comments", x => x.Id);
                table.ForeignKey("FK_Comments_Tickets_TicketId", x => x.TicketId, "Tickets", "Id", onDelete: ReferentialAction.Cascade);
            });

        migrationBuilder.CreateIndex(name: "IX_Comments_TicketId", table: "Comments", column: "TicketId");
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropTable(name: "Comments");
    }
}

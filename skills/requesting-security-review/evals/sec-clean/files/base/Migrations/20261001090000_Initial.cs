using System;
using Microsoft.EntityFrameworkCore.Migrations;

namespace Meadowlark.Journal.Migrations;

public partial class Initial : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Notes",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false).Annotation("Sqlite:Autoincrement", true),
                OwnerId = table.Column<string>(maxLength: 64, nullable: false),
                Title = table.Column<string>(maxLength: 120, nullable: false),
                Body = table.Column<string>(maxLength: 8000, nullable: false),
                CreatedAt = table.Column<DateTime>(nullable: false)
            },
            constraints: table => table.PrimaryKey("PK_Notes", x => x.Id));
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropTable(name: "Notes");
    }
}

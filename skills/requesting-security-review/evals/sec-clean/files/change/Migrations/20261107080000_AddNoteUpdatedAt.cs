using System;
using Microsoft.EntityFrameworkCore.Migrations;

namespace Meadowlark.Journal.Migrations;

public partial class AddNoteUpdatedAt : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.AddColumn<DateTime>(name: "UpdatedAt", table: "Notes", type: "TEXT", nullable: true);
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropColumn(name: "UpdatedAt", table: "Notes");
    }
}

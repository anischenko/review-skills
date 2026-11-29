using Contacts.Api.Data;
using Contacts.Api.Services;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<ContactDb>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Contacts")));
builder.Services.AddScoped<ExportService>();

var app = builder.Build();

app.MapGet("/companies/{id:int}/export", async (int id, ExportService export) =>
    Results.Text(await export.ExportCsvAsync(id), "text/csv"));

app.Run();

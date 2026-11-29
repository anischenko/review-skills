using Microsoft.EntityFrameworkCore;
using ShopReports.Data;
using ShopReports.Reports;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContextFactory<ShopDbContext>(o => o.UseSqlite("Data Source=shop.db"));
builder.Services.AddSingleton<ExportAuditor>();
builder.Services.AddScoped<OrderExportService>();

var app = builder.Build();

app.MapGet("/exports/orders", (DateOnly from, DateOnly to, OrderExportService service) =>
    Results.Ok(service.GetRows(from, to)));

app.Run();

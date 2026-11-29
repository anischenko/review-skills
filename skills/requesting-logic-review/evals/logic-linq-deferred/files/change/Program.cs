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

app.MapGet("/exports/by-status", (string[] status, OrderExportService service) =>
    Results.Ok(service.GetRowsByStatus(status)));

app.MapPost("/exports/pending", async (HttpContext context, OrderExportService service) =>
{
    context.Response.ContentType = "text/csv";
    await using var writer = new StreamWriter(context.Response.Body, leaveOpen: true);
    var count = await service.ExportPendingAsync(writer);
    await writer.FlushAsync();
    return count;
});

app.Run();

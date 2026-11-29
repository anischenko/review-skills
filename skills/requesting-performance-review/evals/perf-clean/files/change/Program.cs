using Microsoft.EntityFrameworkCore;
using ShopOrders;
using ShopOrders.Services;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<OrdersDb>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Orders")));
builder.Services.AddScoped<LegacyExport>();
builder.Services.AddScoped<OrderQueryService>();

var app = builder.Build();
app.MapGet("/", () => "ShopOrders");
app.MapGet("/customers/{customerId:int}/orders", async (int customerId, int? page, OrderQueryService orders, CancellationToken ct) =>
    Results.Ok(await orders.GetPageAsync(customerId, page ?? 1, 25, ct)));
app.Run();

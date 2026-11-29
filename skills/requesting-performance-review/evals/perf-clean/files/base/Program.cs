using Microsoft.EntityFrameworkCore;
using ShopOrders;
using ShopOrders.Services;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<OrdersDb>(o =>
    o.UseSqlServer(builder.Configuration.GetConnectionString("Orders")));
builder.Services.AddScoped<LegacyExport>();

var app = builder.Build();
app.MapGet("/", () => "ShopOrders");
app.Run();

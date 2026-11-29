using Brightloaf.Core.Caching;
using Brightloaf.Core.Catalog;
using Brightloaf.Core.Orders;
using Brightloaf.Data;
using Brightloaf.Web.BackgroundJobs;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddMemoryCache();
builder.Services.AddShopData(builder.Configuration.GetConnectionString("Shop")!);
builder.Services.AddSingleton<ICacheStore, MemoryCacheStore>();
builder.Services.AddScoped<ProductService>();
builder.Services.AddScoped<OrderService>();
builder.Services.AddHostedService<OrderCleanupService>();

var app = builder.Build();
app.MapControllers();
app.Run();

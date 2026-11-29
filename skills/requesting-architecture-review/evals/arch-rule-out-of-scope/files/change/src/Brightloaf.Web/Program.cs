using Brightloaf.Core.Caching;
using Brightloaf.Core.Catalog;
using Brightloaf.Core.Orders;
using Brightloaf.Core.Wishlists;
using Brightloaf.Data;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddControllers();
builder.Services.AddMemoryCache();
builder.Services.AddShopData(builder.Configuration.GetConnectionString("Shop")!);
builder.Services.AddSingleton<ICacheStore, MemoryCacheStore>();
builder.Services.AddScoped<ProductService>();
builder.Services.AddScoped<OrderService>();
builder.Services.AddScoped<WishlistService>();

var app = builder.Build();
app.MapControllers();
app.Run();

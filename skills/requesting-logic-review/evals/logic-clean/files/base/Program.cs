using Loyalty.Orders;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddScoped<CheckoutService>();

var app = builder.Build();
app.MapGet("/", () => "Loyalty service");
app.Run();

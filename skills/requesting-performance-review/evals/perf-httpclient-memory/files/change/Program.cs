using Shop.Api.Models;
using Shop.Api.Services;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton<TaxRateClient>();
builder.Services.AddSingleton<CheckoutService>();
builder.Services.AddSingleton<ShipmentWebhook>();

var app = builder.Build();

app.MapPost("/checkout/quote", async (QuoteRequest request, CheckoutService checkout) =>
    Results.Ok(await checkout.QuoteAsync(request)));

app.Run();

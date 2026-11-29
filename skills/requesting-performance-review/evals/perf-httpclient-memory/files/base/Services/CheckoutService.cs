using Shop.Api.Models;

namespace Shop.Api.Services;

public class CheckoutService
{
    public Task<Quote> QuoteAsync(QuoteRequest request)
    {
        var subtotal = request.Lines.Sum(l => l.UnitPrice * l.Quantity);
        var total = subtotal;
        return Task.FromResult(new Quote(subtotal, 0m, total, $"{total:0.00} {request.Currency}"));
    }
}

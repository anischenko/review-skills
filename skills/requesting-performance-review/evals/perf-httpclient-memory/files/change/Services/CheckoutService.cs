using Shop.Api.Models;

namespace Shop.Api.Services;

public class CheckoutService
{
    private readonly TaxRateClient _tax;

    public CheckoutService(TaxRateClient tax)
    {
        _tax = tax;
    }

    public async Task<Quote> QuoteAsync(QuoteRequest request)
    {
        var subtotal = request.Lines.Sum(l => l.UnitPrice * l.Quantity);
        var rate = await _tax.GetRateAsync(request.Address);
        var tax = Math.Round(subtotal * rate, 2, MidpointRounding.AwayFromZero);
        var total = subtotal + tax;
        return new Quote(subtotal, tax, total, MoneyFormatter.Format(total, request.Currency));
    }
}

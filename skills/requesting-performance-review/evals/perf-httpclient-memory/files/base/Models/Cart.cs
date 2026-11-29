namespace Shop.Api.Models;

public record CartLine(string Sku, int Quantity, decimal UnitPrice);

public record ShippingAddress(string Country, string PostalCode, string Street);

public record QuoteRequest(string Currency, ShippingAddress Address, List<CartLine> Lines);

public record Quote(decimal Subtotal, decimal Tax, decimal Total, string Display);

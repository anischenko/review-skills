namespace Brewline.Cart;

public sealed record CartLine(string Sku, decimal UnitPrice, int Quantity, bool OnSale);

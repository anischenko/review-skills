namespace Downloads.Services;

public record CartLine(string Slug, decimal Price, int Quantity);

public class CartService
{
    private readonly List<CartLine> _lines = new();

    public IReadOnlyList<CartLine> Lines => _lines;

    public void Add(string slug, decimal price, int quantity)
    {
        _lines.Add(new CartLine(slug, price, quantity));
    }

    public int Total()
    {
        return _lines.Sum(l => (int)(l.Price * l.Quantity));
    }
}

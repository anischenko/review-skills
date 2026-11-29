namespace Brightloaf.Core.Catalog;

public class Product
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public string Slug { get; set; } = "";
    public decimal Price { get; set; }
    public int Stock { get; set; }
    public bool Featured { get; set; }
}

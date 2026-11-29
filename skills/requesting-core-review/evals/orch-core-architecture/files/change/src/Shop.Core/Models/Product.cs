namespace Shop.Core.Models;

public class Product
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    public int OnHand { get; set; }
    public int OnOrder { get; set; }
    public int TargetLevel { get; set; }
    public int PackSize { get; set; }
}

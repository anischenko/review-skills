namespace ShopReports.Models;

public class Order
{
    public int Id { get; set; }
    public string Number { get; set; } = "";
    public string CustomerName { get; set; } = "";
    public decimal Total { get; set; }
    public string Status { get; set; } = "Pending";
    public DateTime PlacedUtc { get; set; }
}

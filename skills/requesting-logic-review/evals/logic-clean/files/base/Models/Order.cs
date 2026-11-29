namespace Loyalty.Models;

public class Order
{
    public int Id { get; set; }
    public string Number { get; set; } = "";
    public decimal Total { get; set; }
    public string Status { get; set; } = "Open";
    public DateTime? PaidUtc { get; set; }
}

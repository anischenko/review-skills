namespace Loyalty.Models;

public class Customer
{
    public int Id { get; set; }
    public string Email { get; set; } = "";
    public int Points { get; set; }
    public DateTime PointsExpireUtc { get; set; }
}

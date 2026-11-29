namespace Payments.Domain;

public class Refund
{
    public int Id { get; set; }
    public int OrderId { get; set; }
    public long AmountCents { get; set; }
    public string Reason { get; set; } = "";
    public string IssuedBy { get; set; } = "";
    public DateTime IssuedAt { get; set; }
}

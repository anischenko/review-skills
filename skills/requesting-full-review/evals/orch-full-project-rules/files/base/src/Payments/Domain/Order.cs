namespace Payments.Domain;

public class Order
{
    public int Id { get; set; }
    public string CustomerRef { get; set; } = "";
    public long PaidCents { get; set; }
    public long RefundedCents { get; set; }
    public DateTime PeriodStart { get; set; }
    public int PeriodDays { get; set; }
    public byte[] RowVersion { get; set; } = Array.Empty<byte>();
}

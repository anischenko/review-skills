namespace Billing.Domain;

public class Invoice
{
    public int Id { get; set; }
    public int CustomerId { get; set; }
    public DateTime DueDate { get; set; }
    public decimal Total { get; set; }
    public decimal PaidAmount { get; set; }
    public decimal LateFee { get; set; }
    public bool IsClosed { get; set; }
}

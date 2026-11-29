namespace Invoicing.Domain;

public class Invoice
{
    public string Number { get; set; } = "";
    public string Supplier { get; set; } = "";
    public decimal Amount { get; set; }
    public decimal TaxAmount { get; set; }
    public DateTime DueUtc { get; set; }
    public DateTime ImportedUtc { get; set; }
}

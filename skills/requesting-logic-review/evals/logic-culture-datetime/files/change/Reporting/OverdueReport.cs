using Invoicing.Domain;

namespace Invoicing.Reporting;

public static class OverdueReport
{
    public static IReadOnlyList<Invoice> Overdue(IEnumerable<Invoice> invoices)
    {
        var today = DateTime.Now.Date;
        return invoices
            .Where(i => i.DueUtc.Date < today)
            .OrderBy(i => i.DueUtc)
            .ToList();
    }

    public static decimal TotalOutstanding(IEnumerable<Invoice> invoices)
    {
        return Overdue(invoices).Sum(i => i.Amount + i.TaxAmount);
    }
}

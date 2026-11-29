using Billing.Data;
using Billing.Domain;
using Microsoft.EntityFrameworkCore;

namespace Billing.Services;

public class ReminderService
{
    private readonly BillingDbContext _db;
    private readonly LateFeeCalculator _fees;
    private readonly IMailRelay _mail;

    public ReminderService(BillingDbContext db, LateFeeCalculator fees, IMailRelay mail)
    {
        _db = db;
        _fees = fees;
        _mail = mail;
    }

    public async Task<int> SendOverdueRemindersAsync(DateTime asOf)
    {
        var overdue = await _db.Invoices
            .Where(i => !i.IsClosed && i.DueDate < asOf.Date)
            .ToListAsync();

        var sent = 0;
        foreach (var invoice in overdue)
        {
            var customer = await _db.Customers.FirstAsync(c => c.Id == invoice.CustomerId);

            invoice.LateFee = _fees.Calculate(invoice, asOf);
            var open = invoice.Total - invoice.PaidAmount + invoice.LateFee;

            await _mail.SendAsync(
                customer.Email,
                $"Invoice {invoice.Id} is overdue",
                $"Dear {customer.Name}, an amount of {open:0.00} is open on invoice {invoice.Id}.");
            sent++;
        }

        await _db.SaveChangesAsync();
        return sent;
    }
}

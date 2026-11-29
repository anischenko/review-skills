namespace Mailroom;

public sealed class InvoiceReminderService
{
    private const int ReminderWindowDays = 3;

    private readonly IMailGateway _gateway;
    private readonly TimeProvider _clock;

    public InvoiceReminderService(IMailGateway gateway, TimeProvider clock)
    {
        _gateway = gateway;
        _clock = clock;
    }

    public async Task<int> SendDueRemindersAsync(IEnumerable<Customer> customers, CancellationToken cancellationToken = default)
    {
        var today = DateOnly.FromDateTime(_clock.GetUtcNow().UtcDateTime);
        var sent = 0;

        foreach (var customer in customers)
        {
            if (customer.OptedOut || customer.InvoiceDueOn is not { } dueOn)
            {
                continue;
            }

            var daysLeft = dueOn.DayNumber - today.DayNumber;
            if (daysLeft < 0 || daysLeft > ReminderWindowDays)
            {
                continue;
            }

            var mail = new OutboundMail(customer.Email, "Your invoice is due soon", "Your invoice is due on " + dueOn.ToString("yyyy-MM-dd") + ".");
            if (await _gateway.SendAsync(mail, cancellationToken))
            {
                sent++;
            }
        }

        return sent;
    }
}

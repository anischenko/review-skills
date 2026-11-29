using Mailroom;

namespace Mailroom.LiveTests;

public class InvoiceReminderLiveTests
{
    [Fact]
    public async Task Reminders_are_sent_only_to_customers_who_are_due_and_have_not_opted_out()
    {
        var gateway = new HttpMailGateway(new HttpClient(), LiveSettings.Load());
        var service = new InvoiceReminderService(gateway, TimeProvider.System);
        var today = DateOnly.FromDateTime(DateTime.UtcNow);

        var customers = new[]
        {
            new Customer("due@example.com", false, today.AddDays(2)),
            new Customer("optout@example.com", true, today.AddDays(2)),
            new Customer("later@example.com", false, today.AddDays(30)),
        };

        var sent = await service.SendDueRemindersAsync(customers);

        Assert.Equal(1, sent);
    }
}

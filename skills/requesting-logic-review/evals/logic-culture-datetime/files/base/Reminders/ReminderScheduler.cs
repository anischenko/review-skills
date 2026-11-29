using Invoicing.Domain;

namespace Invoicing.Reminders;

public static class ReminderScheduler
{
    public static bool NeedsReminder(Invoice invoice)
    {
        return invoice.DueUtc < DateTime.Now.AddDays(3);
    }
}

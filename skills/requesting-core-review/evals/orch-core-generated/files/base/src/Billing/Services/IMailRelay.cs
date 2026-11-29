namespace Billing.Services;

public interface IMailRelay
{
    Task SendAsync(string to, string subject, string body);
}

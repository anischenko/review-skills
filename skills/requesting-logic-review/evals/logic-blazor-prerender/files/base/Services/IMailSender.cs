namespace Downloads.Services;

public interface IMailSender
{
    Task SendAsync(string to, string subject, string body);
}

public class LoggingMailSender(ILogger<LoggingMailSender> logger) : IMailSender
{
    public Task SendAsync(string to, string subject, string body)
    {
        logger.LogInformation("Mail to {To}: {Subject}", to, subject);
        return Task.CompletedTask;
    }
}

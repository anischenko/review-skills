namespace Mailroom;

public interface IMailGateway
{
    Task<bool> SendAsync(OutboundMail mail, CancellationToken cancellationToken = default);
}

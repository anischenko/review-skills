using Mailroom;

namespace Mailroom.Tests;

public sealed class FakeMailGateway : IMailGateway
{
    public List<OutboundMail> Sent { get; } = new();

    public Task<bool> SendAsync(OutboundMail mail, CancellationToken cancellationToken = default)
    {
        Sent.Add(mail);
        return Task.FromResult(true);
    }
}

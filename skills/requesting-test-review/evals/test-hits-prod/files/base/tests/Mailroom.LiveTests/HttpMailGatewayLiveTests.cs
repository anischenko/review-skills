using Mailroom;

namespace Mailroom.LiveTests;

[Trait("Category", "Live")]
public class HttpMailGatewayLiveTests
{
    [Fact]
    public async Task Send_does_not_throw()
    {
        var gateway = new HttpMailGateway(new HttpClient(), LiveSettings.Load());

        await gateway.SendAsync(new OutboundMail("ops@example.com", "Mailroom smoke test", "Ignore this message."));
    }

    [Fact]
    public async Task Send_to_a_valid_address_is_accepted()
    {
        var gateway = new HttpMailGateway(new HttpClient(), LiveSettings.Load());

        var accepted = await gateway.SendAsync(new OutboundMail("ops@example.com", "Mailroom smoke test", "Ignore this message."));

        Assert.True(accepted);
    }
}

using Mailroom;

namespace Mailroom.Tests;

public class OutboundMailTests
{
    [Fact]
    public async Task Fake_gateway_records_what_was_sent()
    {
        var gateway = new FakeMailGateway();

        await gateway.SendAsync(new OutboundMail("a@example.com", "Hello", "Body"));

        Assert.Single(gateway.Sent);
        Assert.Equal("a@example.com", gateway.Sent[0].To);
    }
}

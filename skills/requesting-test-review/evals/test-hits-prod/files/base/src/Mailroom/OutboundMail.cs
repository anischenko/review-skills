namespace Mailroom;

public sealed record OutboundMail(string To, string Subject, string Body);

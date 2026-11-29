namespace Mailroom;

public sealed record Customer(string Email, bool OptedOut, DateOnly? InvoiceDueOn);

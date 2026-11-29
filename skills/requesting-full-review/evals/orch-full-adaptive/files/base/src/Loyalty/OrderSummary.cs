namespace Loyalty;

public sealed record OrderSummary(Guid OrderId, Guid CustomerId, decimal Total, DateTime PlacedOn);

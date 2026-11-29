namespace Rentals;

public sealed record Bike(string Id, BikeKind Kind, bool InService)
{
    public bool CanBeRented => InService;
}

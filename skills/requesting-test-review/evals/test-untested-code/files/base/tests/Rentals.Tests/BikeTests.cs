using Rentals;

namespace Rentals.Tests;

public class BikeTests
{
    [Fact]
    public void Bike_in_service_can_be_rented()
    {
        var bike = new Bike("B-1", BikeKind.Standard, true);

        Assert.True(bike.CanBeRented);
    }

    [Fact]
    public void Bike_in_the_workshop_cannot_be_rented()
    {
        var bike = new Bike("B-2", BikeKind.Electric, false);

        Assert.False(bike.CanBeRented);
    }
}

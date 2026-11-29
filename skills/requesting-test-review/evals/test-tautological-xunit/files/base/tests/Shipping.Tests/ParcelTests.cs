using Parcelo.Shipping;

namespace Parcelo.Shipping.Tests;

public class ParcelTests
{
    [Fact]
    public void Volume_is_product_of_the_sides()
    {
        var parcel = new Parcel(1m, 10, 20, 30);

        Assert.Equal(6000, parcel.VolumeCm3);
    }

    [Fact]
    public void Parcel_can_be_created()
    {
        var parcel = new Parcel(2.5m, 10, 10, 10, true);
    }
}

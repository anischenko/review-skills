namespace Parcelo.Shipping;

public sealed record Parcel(decimal WeightKg, int LengthCm, int WidthCm, int HeightCm, bool IsRemoteArea = false)
{
    public int VolumeCm3 => LengthCm * WidthCm * HeightCm;
}

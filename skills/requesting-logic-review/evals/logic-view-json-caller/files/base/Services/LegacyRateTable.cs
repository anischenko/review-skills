namespace Harbourline.Tracking.Services
{
    public static class LegacyRateTable
    {
        private static readonly decimal[] BandPrices = { 4.50m, 6.20m, 8.90m, 12.40m, 18.00m };

        public static decimal PriceFor(int weightGrams)
        {
            int band = weightGrams / 1000;
            if (band >= BandPrices.Length) band = BandPrices.Length - 1;
            return BandPrices[band];
        }
    }
}

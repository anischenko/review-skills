using Harbourline.Tracking.Models;

namespace Harbourline.Tracking.Services
{
    public class ShipmentService
    {
        public ShipmentSummary Summarise(Shipment shipment)
        {
            return new ShipmentSummary
            {
                Id = shipment.Id,
                Reference = shipment.Reference,
                Status = shipment.Status,
                WeightKg = shipment.WeightGrams / 1000m,
                CreatedUtc = shipment.CreatedUtc
            };
        }
    }
}

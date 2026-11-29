using System;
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
                WeightGrams = shipment.WeightGrams,
                BillableKg = (int)Math.Ceiling(shipment.WeightGrams / (double)CarrierRules.BillingStepGrams),
                CarrierCode = shipment.CarrierCode ?? CarrierRules.DefaultCarrier,
                CreatedUtc = shipment.CreatedUtc
            };
        }
    }
}

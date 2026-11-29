using System;

namespace Harbourline.Tracking.Models
{
    public class ShipmentSummary
    {
        public int Id { get; set; }
        public string Reference { get; set; }
        public string Status { get; set; }
        public decimal WeightKg { get; set; }
        public DateTime CreatedUtc { get; set; }
    }
}

using System;

namespace Harbourline.Tracking.Models
{
    public class Shipment
    {
        public int Id { get; set; }
        public string Reference { get; set; }
        public string Status { get; set; }
        public int WeightGrams { get; set; }
        public string CarrierCode { get; set; }
        public DateTime CreatedUtc { get; set; }
    }
}

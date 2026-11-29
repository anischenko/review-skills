using System;

namespace Logistics.Data
{
    public class Shipment
    {
        public long Id { get; set; }
        public string TrackingNumber { get; set; }
        public string CarrierCode { get; set; }
        public string Status { get; set; }
        public DateTime CreatedOn { get; set; }
        public DateTime? DeliveredOn { get; set; }
    }

    public class Carrier
    {
        public int Id { get; set; }
        public string Code { get; set; }
        public string Name { get; set; }
    }
}

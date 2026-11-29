using System.Linq;
using Logistics.Data;

namespace Logistics.Core
{
    public class TrackingInfo
    {
        public string TrackingNumber { get; set; }
        public string Status { get; set; }
        public string CarrierName { get; set; }
        public System.DateTime? DeliveredOn { get; set; }
    }

    public class TrackingService
    {
        public TrackingInfo Lookup(string trackingNumber)
        {
            using (var db = new LogisticsContext())
            {
                var shipment = db.Shipments
                    .AsNoTracking()
                    .FirstOrDefault(s => s.TrackingNumber == trackingNumber);
                if (shipment == null)
                {
                    return null;
                }

                var carrier = db.Carriers
                    .AsNoTracking()
                    .FirstOrDefault(c => c.Code == shipment.CarrierCode);

                return new TrackingInfo
                {
                    TrackingNumber = shipment.TrackingNumber,
                    Status = shipment.Status,
                    CarrierName = carrier == null ? shipment.CarrierCode : carrier.Name,
                    DeliveredOn = shipment.DeliveredOn
                };
            }
        }
    }
}

using System.Linq;
using Logistics.Data;

namespace Logistics.Jobs
{
    public static class CarrierBackfill
    {
        public static int Run(string oldCode, string newCode)
        {
            using (var db = new LogisticsContext())
            {
                var rows = db.Shipments.ToList().Where(s => s.CarrierCode == oldCode).ToList();
                foreach (var s in rows)
                {
                    s.CarrierCode = newCode;
                }
                db.SaveChanges();
                return rows.Count;
            }
        }
    }
}

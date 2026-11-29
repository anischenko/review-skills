using System.Data.Entity;
using Harbourline.Tracking.Models;

namespace Harbourline.Tracking.Data
{
    public class TrackingContext : DbContext
    {
        public TrackingContext() : base("name=TrackingContext")
        {
        }

        public DbSet<Shipment> Shipments { get; set; }
    }
}

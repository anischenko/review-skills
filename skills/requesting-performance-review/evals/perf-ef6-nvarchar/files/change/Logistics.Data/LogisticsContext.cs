using System.Data.Entity;

namespace Logistics.Data
{
    public class LogisticsContext : DbContext
    {
        public LogisticsContext() : base("name=LogisticsDb")
        {
        }

        public DbSet<Shipment> Shipments { get; set; }
        public DbSet<Carrier> Carriers { get; set; }

        protected override void OnModelCreating(DbModelBuilder modelBuilder)
        {
            modelBuilder.Entity<Shipment>().ToTable("Shipments");
            modelBuilder.Entity<Shipment>().Property(s => s.TrackingNumber).IsRequired().HasMaxLength(24);
            modelBuilder.Entity<Shipment>().Property(s => s.CarrierCode).IsRequired().HasMaxLength(8);
            modelBuilder.Entity<Shipment>().Property(s => s.Status).HasMaxLength(16);
            modelBuilder.Entity<Carrier>().ToTable("Carriers");
            modelBuilder.Entity<Carrier>().Property(c => c.Code).IsRequired().HasMaxLength(8);
        }
    }
}

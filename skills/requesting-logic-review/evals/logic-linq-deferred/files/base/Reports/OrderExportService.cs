using Microsoft.EntityFrameworkCore;
using ShopReports.Data;

namespace ShopReports.Reports;

public class OrderExportService(IDbContextFactory<ShopDbContext> factory)
{
    public IReadOnlyList<ExportRow> GetRows(DateOnly from, DateOnly to)
    {
        using var db = factory.CreateDbContext();
        var start = from.ToDateTime(TimeOnly.MinValue, DateTimeKind.Utc);
        var end = to.AddDays(1).ToDateTime(TimeOnly.MinValue, DateTimeKind.Utc);
        return db.Orders
            .AsNoTracking()
            .Where(o => o.PlacedUtc >= start && o.PlacedUtc < end)
            .OrderBy(o => o.PlacedUtc)
            .Select(o => new ExportRow(o.Number, o.CustomerName, o.Total, o.Status))
            .ToList();
    }
}

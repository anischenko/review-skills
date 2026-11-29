using Microsoft.EntityFrameworkCore;
using ShopReports.Data;

namespace ShopReports.Reports;

public class OrderExportService(IDbContextFactory<ShopDbContext> factory, ExportAuditor auditor)
{
    public IEnumerable<ExportRow> GetRows(DateOnly from, DateOnly to)
    {
        using var db = factory.CreateDbContext();
        var start = from.ToDateTime(TimeOnly.MinValue, DateTimeKind.Utc);
        var end = to.AddDays(1).ToDateTime(TimeOnly.MinValue, DateTimeKind.Utc);
        return db.Orders
            .AsNoTracking()
            .Where(o => o.PlacedUtc >= start && o.PlacedUtc < end)
            .OrderBy(o => o.PlacedUtc)
            .Select(o => new ExportRow(o.Number, o.CustomerName, o.Total, o.Status));
    }

    public IReadOnlyList<ExportRow> GetRowsByStatus(IEnumerable<string> statuses)
    {
        using var db = factory.CreateDbContext();
        var queries = new List<IQueryable<ExportRow>>();
        foreach (var status in statuses)
        {
            queries.Add(db.Orders
                .Where(o => o.Status == status)
                .Select(o => new ExportRow(o.Number, o.CustomerName, o.Total, o.Status)));
        }
        return queries.SelectMany(q => q).ToList();
    }

    public async Task<int> ExportPendingAsync(TextWriter output)
    {
        await using var db = await factory.CreateDbContextAsync();
        var rows = db.Orders
            .Where(o => o.Status == "Pending")
            .AsEnumerable()
            .Select(o =>
            {
                auditor.Record(o.Number);
                return new ExportRow(o.Number, o.CustomerName, o.Total, o.Status);
            });

        await output.WriteLineAsync($"# {rows.Count()} pending orders");
        foreach (var row in rows)
        {
            await output.WriteLineAsync(CsvFormat.Line(row));
        }
        return auditor.RecordedCount;
    }
}

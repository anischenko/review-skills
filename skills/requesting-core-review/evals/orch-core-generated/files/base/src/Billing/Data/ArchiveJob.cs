using Microsoft.EntityFrameworkCore;

namespace Billing.Data;

public class ArchiveJob
{
    private readonly BillingDbContext _db;

    public ArchiveJob(BillingDbContext db) => _db = db;

    public async Task<int> CountArchivableAsync(DateTime cutoff)
    {
        var all = await _db.Invoices.ToListAsync();
        return all.Count(i => i.IsClosed && i.DueDate < cutoff);
    }
}

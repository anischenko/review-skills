using Contacts.Api.Data;
using Microsoft.EntityFrameworkCore;

namespace Contacts.Api.Services;

public class ExportService
{
    private readonly ContactDb _db;

    public ExportService(ContactDb db)
    {
        _db = db;
    }

    public async Task<string> ExportCsvAsync(int companyId)
    {
        var contacts = await _db.Contacts
            .Where(c => c.CompanyId == companyId)
            .OrderBy(c => c.Email)
            .ToListAsync();

        var csv = "email,full_name\n";
        foreach (var c in contacts)
        {
            csv += c.Email + "," + c.FullName + "\n";
        }
        return csv;
    }
}

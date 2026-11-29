using Contacts.Api.Data;
using Contacts.Api.Models;
using Microsoft.EntityFrameworkCore;

namespace Contacts.Api.Services;

public record ImportRow(string Email, string FullName, string Company);

public record ImportResult(int Added, int SkippedDuplicate, int SkippedBlocked);

public class ContactImportService
{
    private static readonly string[] BlockedDomains =
    {
        "mailinator.example", "tempmail.example", "trashbox.example",
        "burner.example", "nomail.example", "spam.example"
    };

    private readonly ContactDb _db;

    public ContactImportService(ContactDb db)
    {
        _db = db;
    }

    public async Task<ImportResult> ImportAsync(TextReader csv, CancellationToken ct)
    {
        var rows = ParseRows(csv);

        var existingEmails = await _db.Contacts
            .AsNoTracking()
            .Select(c => c.Email)
            .ToListAsync(ct);
        var companies = await _db.Companies.AsNoTracking().ToListAsync(ct);

        int added = 0, duplicates = 0, blocked = 0;
        foreach (var row in rows)
        {
            var domain = row.Email[(row.Email.IndexOf('@') + 1)..];
            if (BlockedDomains.Contains(domain, StringComparer.OrdinalIgnoreCase))
            {
                blocked++;
                continue;
            }

            if (existingEmails.Contains(row.Email, StringComparer.OrdinalIgnoreCase))
            {
                duplicates++;
                continue;
            }

            var company = companies.FirstOrDefault(c =>
                string.Equals(c.Name, row.Company, StringComparison.OrdinalIgnoreCase));
            if (company == null)
            {
                company = new Company { Name = row.Company };
                _db.Companies.Add(company);
                companies.Add(company);
            }

            _db.Contacts.Add(new Contact
            {
                Email = row.Email,
                FullName = row.FullName,
                Company = company,
                CreatedUtc = DateTime.UtcNow
            });
            existingEmails.Add(row.Email);
            added++;
        }

        await _db.SaveChangesAsync(ct);
        return new ImportResult(added, duplicates, blocked);
    }

    private static List<ImportRow> ParseRows(TextReader csv)
    {
        var rows = new List<ImportRow>();
        var header = csv.ReadLine();
        string? line;
        while ((line = csv.ReadLine()) != null)
        {
            var parts = line.Split(',');
            if (parts.Length < 3 || !parts[0].Contains('@'))
            {
                continue;
            }
            rows.Add(new ImportRow(parts[0].Trim(), parts[1].Trim(), parts[2].Trim()));
        }
        return rows;
    }
}

using System.Globalization;
using Invoicing.Domain;

namespace Invoicing.Import;

public class InvoiceCsvParser
{
    public IReadOnlyList<Invoice> Parse(TextReader reader, SupplierFormat format)
    {
        var culture = CultureInfo.GetCultureInfo(format.Locale);
        var invoices = new List<Invoice>();
        var importedUtc = DateTime.UtcNow;
        var isHeader = true;

        string? line;
        while ((line = reader.ReadLine()) is not null)
        {
            if (isHeader)
            {
                isHeader = false;
                continue;
            }
            if (string.IsNullOrWhiteSpace(line)) continue;

            var cols = line.Split(';');
            invoices.Add(new Invoice
            {
                Number = cols[0].Trim(),
                Supplier = format.Name,
                Amount = decimal.Parse(cols[2], NumberStyles.Number, culture),
                TaxAmount = cols.Length > 4 ? decimal.Parse(cols[4]) : 0m,
                DueUtc = DateTime.ParseExact(
                    cols[3].Trim(), format.DateFormat, CultureInfo.InvariantCulture,
                    DateTimeStyles.AssumeUniversal | DateTimeStyles.AdjustToUniversal),
                ImportedUtc = importedUtc
            });
        }
        return invoices;
    }
}

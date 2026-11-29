using System.Globalization;

namespace ShopReports.Reports;

public static class CsvFormat
{
    public static string Line(ExportRow row)
    {
        return string.Join(',',
            Quote(row.Number),
            Quote(row.CustomerName),
            row.Total.ToString("0.00", CultureInfo.InvariantCulture),
            Quote(row.Status));
    }

    private static string Quote(string value) => "\"" + value.Replace("\"", "\"\"") + "\"";
}

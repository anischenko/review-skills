namespace Invoicing.Import;

public record SupplierFormat(string Name, string Locale, string DateFormat)
{
    public static readonly SupplierFormat BrandtGmbH = new("Brandt GmbH", "de-DE", "dd.MM.yyyy");
    public static readonly SupplierFormat NorthquayLtd = new("Northquay Ltd", "en-GB", "dd/MM/yyyy");
}

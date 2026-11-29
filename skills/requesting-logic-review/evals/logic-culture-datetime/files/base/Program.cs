using Invoicing.Import;

var path = args.Length > 0 ? args[0] : "invoices.csv";
using var reader = new StreamReader(path);
var invoices = new InvoiceCsvParser().Parse(reader, SupplierFormat.BrandtGmbH);
Console.WriteLine($"Imported {invoices.Count} invoices");

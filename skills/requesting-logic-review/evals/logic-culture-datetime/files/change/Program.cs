using Invoicing.Import;
using Invoicing.Reporting;

var path = args.Length > 0 ? args[0] : "invoices.csv";
using var reader = new StreamReader(path);
var invoices = new InvoiceCsvParser().Parse(reader, SupplierFormat.BrandtGmbH);
Console.WriteLine($"Imported {invoices.Count} invoices");

var overdue = OverdueReport.Overdue(invoices);
Console.WriteLine($"{overdue.Count} overdue, outstanding {OverdueReport.TotalOutstanding(invoices):N2}");

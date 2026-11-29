namespace ShopReports.Reports;

public class ExportAuditor(ILogger<ExportAuditor> logger)
{
    private readonly List<string> _recorded = new();
    private readonly object _gate = new();

    public int RecordedCount
    {
        get { lock (_gate) return _recorded.Count; }
    }

    public void Record(string orderNumber)
    {
        lock (_gate) _recorded.Add(orderNumber);
        logger.LogInformation("Order {Number} exported", orderNumber);
    }
}

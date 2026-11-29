namespace PlantMonitor.Services;

public record Reading(int SensorId, string Name, double Value, DateTime At);

public class ReadingFeed
{
    private readonly Dictionary<int, Reading> _latest = new();
    private readonly object _gate = new();

    public event Func<IReadOnlyList<Reading>, Task>? BatchReceived;

    public IReadOnlyList<Reading> Snapshot()
    {
        lock (_gate)
        {
            return _latest.Values.ToList();
        }
    }

    public void Publish(IReadOnlyList<Reading> batch)
    {
        lock (_gate)
        {
            foreach (var r in batch)
            {
                _latest[r.SensorId] = r;
            }
        }

        var handlers = BatchReceived;
        if (handlers == null)
        {
            return;
        }
        foreach (Func<IReadOnlyList<Reading>, Task> h in handlers.GetInvocationList())
        {
            _ = h(batch);
        }
    }
}

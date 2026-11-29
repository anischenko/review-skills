using System.Collections.Concurrent;

namespace Brightloaf.Core.Catalog;

public class ProductViewCache
{
    private static readonly ConcurrentDictionary<string, int> Views = new();

    public void Record(string slug) => Views.AddOrUpdate(slug, 1, (_, n) => n + 1);

    public IReadOnlyList<string> Top(int count)
        => Views.OrderByDescending(v => v.Value).Take(count).Select(v => v.Key).ToList();
}

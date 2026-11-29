using Microsoft.Extensions.Caching.Memory;

namespace Brightloaf.Core.Caching;

public class MemoryCacheStore : ICacheStore
{
    private readonly IMemoryCache _cache;

    public MemoryCacheStore(IMemoryCache cache) => _cache = cache;

    public async Task<T> GetOrCreateAsync<T>(string key, TimeSpan ttl, Func<Task<T>> factory)
    {
        var value = await _cache.GetOrCreateAsync("brightloaf:" + key, entry =>
        {
            entry.AbsoluteExpirationRelativeToNow = ttl;
            return factory();
        });
        return value!;
    }

    public void Remove(string key) => _cache.Remove("brightloaf:" + key);
}

namespace Brightloaf.Core.Caching;

public interface ICacheStore
{
    Task<T> GetOrCreateAsync<T>(string key, TimeSpan ttl, Func<Task<T>> factory);
    void Remove(string key);
}

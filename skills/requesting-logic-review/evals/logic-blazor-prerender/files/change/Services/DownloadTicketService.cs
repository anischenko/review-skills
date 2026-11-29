using System.Collections.Concurrent;

namespace Downloads.Services;

public record DownloadTicket(Guid Id, string Slug, string Email, DateTime ExpiresUtc);

public class DownloadTicketService
{
    private readonly ConcurrentDictionary<string, DownloadTicket> _tickets = new();

    public Task<DownloadTicket> CreateOrGetAsync(string slug, string email)
    {
        var ticket = _tickets.GetOrAdd(
            email + "|" + slug,
            _ => new DownloadTicket(Guid.NewGuid(), slug, email, DateTime.UtcNow.AddHours(24)));
        return Task.FromResult(ticket);
    }
}

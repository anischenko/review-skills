using Brightloaf.Core.Orders;
using Brightloaf.Data;
using Microsoft.EntityFrameworkCore;

namespace Brightloaf.Web.BackgroundJobs;

public class OrderCleanupService : BackgroundService
{
    private static readonly TimeSpan Interval = TimeSpan.FromHours(24);

    private readonly IServiceScopeFactory _scopes;
    private readonly ILogger<OrderCleanupService> _logger;

    public OrderCleanupService(IServiceScopeFactory scopes, ILogger<OrderCleanupService> logger)
    {
        _scopes = scopes;
        _logger = logger;
    }

    protected override async Task ExecuteAsync(CancellationToken stoppingToken)
    {
        while (!stoppingToken.IsCancellationRequested)
        {
            using var scope = _scopes.CreateScope();
            var db = scope.ServiceProvider.GetRequiredService<ShopDbContext>();

            var cutoff = DateTime.UtcNow.AddMonths(-24);
            var removed = await db.Orders
                .Where(o => o.Status == OrderStatus.Cancelled && o.CreatedUtc < cutoff)
                .ExecuteDeleteAsync(stoppingToken);

            _logger.LogInformation("Removed {Count} cancelled orders", removed);
            await Task.Delay(Interval, stoppingToken);
        }
    }
}

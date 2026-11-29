using Brightloaf.Core.Carts;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

namespace Brightloaf.Jobs;

public class PurgeAbandonedCartsJob : JobBase
{
    private readonly CartService _carts;
    private readonly ILogger<PurgeAbandonedCartsJob> _logger;

    public PurgeAbandonedCartsJob(CartService carts, IHostEnvironment env, ILogger<PurgeAbandonedCartsJob> logger)
        : base(env, logger)
    {
        _carts = carts;
        _logger = logger;
    }

    public override string Name => "purge-abandoned-carts";

    protected override bool IsDestructive => true;

    protected override async Task ExecuteAsync(CancellationToken ct)
    {
        var removed = await _carts.PurgeAbandonedAsync(TimeSpan.FromDays(30), ct);
        _logger.LogInformation("Removed {Count} abandoned carts", removed);
    }
}

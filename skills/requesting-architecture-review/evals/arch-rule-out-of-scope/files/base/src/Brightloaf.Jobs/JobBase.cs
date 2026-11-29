using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;

namespace Brightloaf.Jobs;

public abstract class JobBase
{
    private readonly IHostEnvironment _env;
    private readonly ILogger _logger;

    protected JobBase(IHostEnvironment env, ILogger logger)
    {
        _env = env;
        _logger = logger;
    }

    public abstract string Name { get; }

    protected virtual bool IsDestructive => false;

    protected abstract Task ExecuteAsync(CancellationToken ct);

    public async Task RunAsync(CancellationToken ct)
    {
        if (IsDestructive && !_env.IsProduction())
        {
            _logger.LogInformation("Skipping destructive job {Job} in {Env}", Name, _env.EnvironmentName);
            return;
        }

        _logger.LogInformation("Job {Job} started", Name);
        await ExecuteAsync(ct);
        _logger.LogInformation("Job {Job} finished", Name);
    }
}

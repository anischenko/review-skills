using Brightloaf.Core.Carts;
using Brightloaf.Data;
using Brightloaf.Jobs;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;

var builder = Host.CreateApplicationBuilder(args);
builder.Services.AddShopData(builder.Configuration.GetConnectionString("Shop")!);
builder.Services.AddScoped<CartService>();
builder.Services.AddScoped<JobBase, PurgeAbandonedCartsJob>();

using var host = builder.Build();
using var scope = host.Services.CreateScope();
var job = scope.ServiceProvider.GetServices<JobBase>().Single(j => j.Name == args[0]);
await job.RunAsync(CancellationToken.None);

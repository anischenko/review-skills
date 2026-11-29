using PlantMonitor.Components;
using PlantMonitor.Services;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddRazorComponents().AddInteractiveServerComponents();
builder.Services.AddSingleton<SiteDirectory>();
builder.Services.AddSingleton<ReadingFeed>();

var app = builder.Build();
app.UseStaticFiles();
app.UseAntiforgery();
app.MapRazorComponents<App>().AddInteractiveServerRenderMode();
app.MapPost("/ingest", (IReadOnlyList<Reading> batch, ReadingFeed feed) =>
{
    feed.Publish(batch);
    return Results.Accepted();
});
app.Run();

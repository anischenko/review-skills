using Downloads.Components;
using Downloads.Services;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddRazorComponents().AddInteractiveServerComponents();
builder.Services.AddSingleton<ProductCatalog>();
builder.Services.AddSingleton<DownloadTicketService>();
builder.Services.AddSingleton<IMailSender, LoggingMailSender>();
builder.Services.AddScoped<CartService>();
builder.Services.AddScoped<ICurrentUser, DemoCurrentUser>();

var app = builder.Build();
app.UseStaticFiles();
app.UseAntiforgery();
app.MapRazorComponents<App>().AddInteractiveServerRenderMode();
app.Run();

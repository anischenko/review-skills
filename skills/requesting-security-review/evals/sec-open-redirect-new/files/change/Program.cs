using HarborLearning.Portal.Services;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Localization;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddControllersWithViews();
builder.Services.AddSingleton<UserStore>();
builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme)
    .AddCookie(o =>
    {
        o.LoginPath = "/Account/Login";
        o.Cookie.HttpOnly = true;
        o.Cookie.SecurePolicy = CookieSecurePolicy.Always;
    });

var app = builder.Build();

app.UseRequestLocalization(o =>
{
    o.SetDefaultCulture("en")
        .AddSupportedCultures(SupportedCultures.All)
        .AddSupportedUICultures(SupportedCultures.All);
    o.RequestCultureProviders.Insert(0, new CookieRequestCultureProvider { CookieName = "portal_culture" });
});
app.UseStaticFiles();
app.UseAuthentication();
app.UseAuthorization();
app.MapDefaultControllerRoute();
app.Run();

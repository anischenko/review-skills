using HarborLearning.Portal.Services;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace HarborLearning.Portal.Controllers;

[AllowAnonymous]
public class LocaleController : Controller
{
    private const string CookieName = "portal_culture";

    [HttpGet]
    public IActionResult Set(string culture, string? returnUrl)
    {
        if (!SupportedCultures.IsSupported(culture))
        {
            return BadRequest();
        }

        Response.Cookies.Append(CookieName, culture, new CookieOptions
        {
            Expires = DateTimeOffset.UtcNow.AddYears(1),
            HttpOnly = true,
            Secure = true,
            SameSite = SameSiteMode.Lax
        });

        return Redirect(returnUrl ?? "/");
    }

    [HttpGet]
    public IActionResult Reset(string? returnUrl)
    {
        Response.Cookies.Delete(CookieName);
        return Redirect(SafeReturn(returnUrl));
    }

    private string SafeReturn(string? returnUrl)
    {
        return !string.IsNullOrEmpty(returnUrl) && Url.IsLocalUrl(returnUrl) ? returnUrl : "/";
    }
}

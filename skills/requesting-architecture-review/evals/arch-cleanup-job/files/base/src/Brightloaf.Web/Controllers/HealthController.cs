using Brightloaf.Data;
using Microsoft.AspNetCore.Mvc;

namespace Brightloaf.Web.Controllers;

[ApiController]
[Route("health")]
public class HealthController : ControllerBase
{
    private readonly ShopDbContext _db;

    public HealthController(ShopDbContext db) => _db = db;

    [HttpGet]
    public async Task<IActionResult> Get(CancellationToken ct)
        => await _db.Database.CanConnectAsync(ct) ? Ok("ok") : StatusCode(503);
}

using Brightloaf.Data;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace Brightloaf.Web.Controllers;

[ApiController]
[Route("export")]
public class LegacyExportController : ControllerBase
{
    private readonly ShopDbContext _db;

    public LegacyExportController(ShopDbContext db) => _db = db;

    [HttpGet("orders")]
    public async Task<IActionResult> Orders(CancellationToken ct)
        => Ok(await _db.Orders.AsNoTracking().OrderByDescending(o => o.CreatedUtc).Take(500).ToListAsync(ct));
}

using Brightloaf.Core.Wishlists;
using Microsoft.AspNetCore.Mvc;

namespace Brightloaf.Web.Controllers;

[ApiController]
[Route("wishlist")]
public class WishlistController : ControllerBase
{
    private readonly WishlistService _wishlist;

    public WishlistController(WishlistService wishlist) => _wishlist = wishlist;

    [HttpGet]
    public async Task<IActionResult> Get([FromQuery] string email, CancellationToken ct)
        => Ok(await _wishlist.GetAsync(email, ct));

    [HttpPost("{productId:int}")]
    public async Task<IActionResult> Add(int productId, [FromQuery] string email, CancellationToken ct)
    {
        await _wishlist.AddAsync(email, productId, ct);
        return NoContent();
    }
}

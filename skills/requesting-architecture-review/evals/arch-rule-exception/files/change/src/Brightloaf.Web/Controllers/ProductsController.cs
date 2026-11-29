using Brightloaf.Core.Catalog;
using Microsoft.AspNetCore.Mvc;

namespace Brightloaf.Web.Controllers;

[ApiController]
[Route("products")]
public class ProductsController : ControllerBase
{
    private readonly ProductService _products;

    public ProductsController(ProductService products) => _products = products;

    [HttpGet("{slug}")]
    public async Task<IActionResult> Get(string slug, CancellationToken ct)
    {
        var product = await _products.GetBySlugAsync(slug, ct);
        return product is null ? NotFound() : Ok(product);
    }

    [HttpGet("featured")]
    public async Task<IActionResult> Featured(CancellationToken ct)
        => Ok(await _products.GetFeaturedAsync(ct));

    [HttpGet("popular")]
    public IActionResult Popular() => Ok(_products.GetPopularSlugs(5));
}

using Brightloaf.Core.Catalog;
using Brightloaf.Data;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace Brightloaf.Web.Controllers;

[ApiController]
[Route("products")]
public class ProductsController : ControllerBase
{
    private readonly ProductService _products;
    private readonly ShopDbContext _db;

    public ProductsController(ProductService products, ShopDbContext db)
    {
        _products = products;
        _db = db;
    }

    [HttpGet("{slug}")]
    public async Task<IActionResult> Get(string slug, CancellationToken ct)
    {
        var product = await _products.GetBySlugAsync(slug, ct);
        return product is null ? NotFound() : Ok(product);
    }

    [HttpGet("featured")]
    public async Task<IActionResult> Featured(CancellationToken ct)
        => Ok(await _products.GetFeaturedAsync(ct));

    [HttpGet("{id:int}/stock")]
    public async Task<IActionResult> Stock(int id, CancellationToken ct)
    {
        var stock = await _db.Products.AsNoTracking()
            .Where(p => p.Id == id)
            .Select(p => (int?)p.Stock)
            .SingleOrDefaultAsync(ct);
        return stock is null ? NotFound() : Ok(new { id, stock });
    }
}

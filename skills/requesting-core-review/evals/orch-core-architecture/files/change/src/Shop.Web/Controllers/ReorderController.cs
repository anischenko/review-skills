using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Shop.Core.Services;
using Shop.Data;

namespace Shop.Web.Controllers;

public class ReorderController : Controller
{
    private readonly ShopDbContext _db;
    private readonly ReorderAdvisor _advisor;

    public ReorderController(ShopDbContext db, ReorderAdvisor advisor)
    {
        _db = db;
        _advisor = advisor;
    }

    public async Task<IActionResult> Index()
    {
        var products = await _db.Products
            .AsNoTracking()
            .Where(p => p.TargetLevel > p.OnHand + p.OnOrder)
            .OrderBy(p => p.Name)
            .ToListAsync();

        var rows = products
            .Select(p => new ReorderRow(p.Id, p.Name, _advisor.SuggestedQuantity(p)))
            .Where(r => r.Quantity > 0)
            .ToList();

        return View(rows);
    }
}

public record ReorderRow(int ProductId, string Name, int Quantity);

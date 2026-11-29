using System.Security.Claims;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using Pinecrest.Support.Web.Data;

namespace Pinecrest.Support.Web.Controllers;

[Authorize]
public class TicketsController : Controller
{
    private readonly SupportDb _db;

    public TicketsController(SupportDb db)
    {
        _db = db;
    }

    private int CustomerId => int.Parse(User.FindFirstValue("customer_id")!);

    public async Task<IActionResult> Index()
    {
        var query = _db.Tickets.AsQueryable();
        if (!User.IsInRole("Agent"))
        {
            query = query.Where(t => t.CustomerId == CustomerId);
        }

        return View(await query.OrderByDescending(t => t.CreatedAt).ToListAsync());
    }

    public async Task<IActionResult> Details(int id)
    {
        var ticket = await _db.Tickets.FirstOrDefaultAsync(t => t.Id == id);
        if (ticket == null || (!User.IsInRole("Agent") && ticket.CustomerId != CustomerId))
        {
            return NotFound();
        }

        return View(ticket);
    }
}

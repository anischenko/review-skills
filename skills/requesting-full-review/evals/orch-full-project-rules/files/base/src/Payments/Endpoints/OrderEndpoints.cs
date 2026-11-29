using Microsoft.EntityFrameworkCore;
using Payments.Data;

namespace Payments.Endpoints;

public static class OrderEndpoints
{
    public static void MapOrderEndpoints(this IEndpointRouteBuilder app)
    {
        var group = app.MapGroup("/orders").RequireAuthorization("Support");

        group.MapGet("/{id:int}", async (int id, PaymentsDbContext db) =>
        {
            var order = await db.Orders.AsNoTracking().FirstOrDefaultAsync(o => o.Id == id);
            return order is null ? Results.NotFound() : Results.Ok(new { order.Id, order.PaidCents, order.RefundedCents });
        });
    }
}

using System.Security.Claims;
using Microsoft.EntityFrameworkCore;
using Payments.Data;
using Payments.Domain;
using Payments.Services;

namespace Payments.Endpoints;

public record RefundRequest(long AmountCents, string Reason);

public static class RefundEndpoints
{
    public static void MapRefundEndpoints(this IEndpointRouteBuilder app)
    {
        var group = app.MapGroup("/orders/{orderId:int}/refunds").RequireAuthorization("Support");

        group.MapPost("/", async (int orderId, RefundRequest request, ClaimsPrincipal user,
            PaymentsDbContext db, RefundCalculator calculator) =>
        {
            if (request.AmountCents <= 0 || string.IsNullOrWhiteSpace(request.Reason) || request.Reason.Length > 200)
            {
                return Results.BadRequest("Amount must be positive and a reason of up to 200 characters is required.");
            }

            var order = await db.Orders.FirstOrDefaultAsync(o => o.Id == orderId);
            if (order is null)
            {
                return Results.NotFound();
            }

            if (request.AmountCents > calculator.Remaining(order.PaidCents, order.RefundedCents))
            {
                return Results.Conflict("The refund exceeds what is left to refund.");
            }

            order.RefundedCents += request.AmountCents;
            db.Refunds.Add(new Refund
            {
                OrderId = order.Id,
                AmountCents = request.AmountCents,
                Reason = request.Reason.Trim(),
                IssuedBy = user.Identity?.Name ?? "unknown",
                IssuedAt = DateTime.UtcNow
            });

            try
            {
                await db.SaveChangesAsync();
            }
            catch (DbUpdateConcurrencyException)
            {
                return Results.Conflict("The order changed while the refund was issued. Try again.");
            }

            return Results.Created($"/orders/{order.Id}", new { order.Id, order.RefundedCents });
        });

        group.MapGet("/suggestion", async (int orderId, DateTime asOf, PaymentsDbContext db, RefundCalculator calculator) =>
        {
            var order = await db.Orders.AsNoTracking().FirstOrDefaultAsync(o => o.Id == orderId);
            if (order is null)
            {
                return Results.NotFound();
            }

            var daysUsed = (int)(asOf.Date - order.PeriodStart.Date).TotalDays;
            var suggested = calculator.ProratedRefundCents(order.PaidCents, daysUsed, order.PeriodDays);
            var capped = Math.Min(suggested, calculator.Remaining(order.PaidCents, order.RefundedCents));

            return Results.Ok(new { order.Id, SuggestedCents = capped });
        });
    }
}

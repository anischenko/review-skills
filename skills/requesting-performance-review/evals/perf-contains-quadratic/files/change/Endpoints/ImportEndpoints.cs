using Contacts.Api.Services;

namespace Contacts.Api.Endpoints;

public static class ImportEndpoints
{
    public static void MapImportEndpoints(this WebApplication app)
    {
        app.MapPost("/contacts/import", async (HttpRequest request, ContactImportService import, CancellationToken ct) =>
        {
            using var reader = new StreamReader(request.Body);
            var result = await import.ImportAsync(reader, ct);
            return Results.Ok(result);
        });
    }
}

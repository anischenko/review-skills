using Meadowlark.Journal.Data;
using Microsoft.EntityFrameworkCore;

namespace Meadowlark.Journal.Services;

public class NoteService
{
    private readonly IDbContextFactory<JournalDb> _factory;

    public NoteService(IDbContextFactory<JournalDb> factory)
    {
        _factory = factory;
    }

    public async Task<List<Note>> ListAsync(string ownerId)
    {
        await using var db = await _factory.CreateDbContextAsync();
        return await db.Notes
            .Where(n => n.OwnerId == ownerId)
            .OrderByDescending(n => n.CreatedAt)
            .ToListAsync();
    }
}

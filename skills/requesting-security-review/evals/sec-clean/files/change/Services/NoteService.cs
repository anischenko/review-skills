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

    public async Task<Note?> GetAsync(string ownerId, int id)
    {
        await using var db = await _factory.CreateDbContextAsync();
        return await db.Notes.FirstOrDefaultAsync(n => n.Id == id && n.OwnerId == ownerId);
    }

    public async Task<bool> UpdateAsync(string ownerId, int id, string title, string body)
    {
        await using var db = await _factory.CreateDbContextAsync();
        var note = await db.Notes.FirstOrDefaultAsync(n => n.Id == id && n.OwnerId == ownerId);
        if (note == null)
        {
            return false;
        }

        note.Title = title.Trim();
        note.Body = body;
        note.UpdatedAt = DateTime.UtcNow;
        await db.SaveChangesAsync();
        return true;
    }
}

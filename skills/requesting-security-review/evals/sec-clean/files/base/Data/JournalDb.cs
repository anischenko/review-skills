using Microsoft.EntityFrameworkCore;

namespace Meadowlark.Journal.Data;

public class JournalDb : DbContext
{
    public JournalDb(DbContextOptions<JournalDb> options) : base(options)
    {
    }

    public DbSet<Note> Notes => Set<Note>();
}

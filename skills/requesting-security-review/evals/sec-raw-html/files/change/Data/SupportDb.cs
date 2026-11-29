using Microsoft.EntityFrameworkCore;
using Pinecrest.Support.Web.Models;

namespace Pinecrest.Support.Web.Data;

public class SupportDb : DbContext
{
    public SupportDb(DbContextOptions<SupportDb> options) : base(options)
    {
    }

    public DbSet<Ticket> Tickets => Set<Ticket>();

    public DbSet<TicketComment> Comments => Set<TicketComment>();
}

using Contacts.Api.Models;
using Microsoft.EntityFrameworkCore;

namespace Contacts.Api.Data;

public class ContactDb : DbContext
{
    public ContactDb(DbContextOptions<ContactDb> options) : base(options)
    {
    }

    public DbSet<Contact> Contacts => Set<Contact>();
    public DbSet<Company> Companies => Set<Company>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Contact>().HasIndex(c => c.Email).IsUnique();
        modelBuilder.Entity<Company>().HasIndex(c => c.Name);
    }
}

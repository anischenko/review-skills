using Microsoft.EntityFrameworkCore;
using ShopReports.Models;

namespace ShopReports.Data;

public class ShopDbContext(DbContextOptions<ShopDbContext> options) : DbContext(options)
{
    public DbSet<Order> Orders => Set<Order>();
}

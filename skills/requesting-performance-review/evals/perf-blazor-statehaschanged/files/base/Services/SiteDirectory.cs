namespace PlantMonitor.Services;

public record Site(int Id, string Name, string Region);

public class SiteDirectory
{
    private readonly List<Site> _sites = Enumerable.Range(1, 400)
        .Select(i => new Site(i, "Site " + i, i % 2 == 0 ? "north" : "south"))
        .ToList();

    public IReadOnlyList<Site> All() => _sites;
}

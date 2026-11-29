using Inkwell.Slugs;

namespace Inkwell.Slugs.Tests;

public class ReadingTimeTests
{
    [Test]
    public void Long_article_takes_some_minutes()
    {
        var minutes = ReadingTime.Minutes(1500);

        Assert.That(minutes, Is.GreaterThan(0));
    }

    [Test]
    public void Empty_article_takes_no_time()
    {
        Assert.That(ReadingTime.Minutes(0), Is.EqualTo(0));
    }
}

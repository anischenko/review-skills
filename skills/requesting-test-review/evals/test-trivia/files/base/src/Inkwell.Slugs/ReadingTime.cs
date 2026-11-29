namespace Inkwell.Slugs;

public static class ReadingTime
{
    private const int WordsPerMinute = 200;

    public static int Minutes(int wordCount)
    {
        if (wordCount <= 0)
        {
            return 0;
        }

        return (wordCount + WordsPerMinute - 1) / WordsPerMinute;
    }
}

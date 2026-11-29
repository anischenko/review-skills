using Inkwell.Slugs;

namespace Inkwell.Slugs.Tests;

public class SlugGeneratorTests
{
    [Test]
    public void Slugify_lowercases_and_joins_words_with_a_dash()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Hello, World!"), Is.EqualTo("hello-world"));
    }

    [Test]
    public void ShouldCollapseRepeatedSeparators()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Spaces   and --- dashes"), Is.EqualTo("spaces-and-dashes"));
    }

    [Test]
    public void trims_separators_at_both_ends()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("  (draft) post!  "), Is.EqualTo("draft-post"));
    }

    [Test]
    public void Digits_are_kept()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Top 10 tips"), Is.EqualTo("top-10-tips"));
    }

    [Test]
    public void Letters_with_diacritics_are_transliterated()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Größe über alles"), Is.EqualTo("grosse-uber-alles"));
        Assert.That(generator.Slugify("Año nuevo"), Is.EqualTo("ano-nuevo"));
    }

    [Test]
    public void Symbols_only_give_an_empty_slug()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("!!! ???"), Is.EqualTo(""));
    }

    [Test]
    public void Slug_is_cut_to_max_length_without_a_trailing_separator()
    {
        var generator = new SlugGenerator(new SlugOptions { MaxLength = 10 });

        Assert.That(generator.Slugify("The quick brown fox"), Is.EqualTo("the-quick"));
    }

    [Test]
    public void Slug_of_exactly_max_length_is_left_alone()
    {
        var generator = new SlugGenerator(new SlugOptions { MaxLength = 9 });

        Assert.That(generator.Slugify("The quick"), Is.EqualTo("the-quick"));
    }

    [Test]
    public void Custom_separator_is_used()
    {
        var generator = new SlugGenerator(new SlugOptions { Separator = '_' });

        Assert.That(generator.Slugify("a b c"), Is.EqualTo("a_b_c"));
    }

    [Test]
    public void A_with_umlaut_and_a_with_ring_become_a()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Bär"), Is.EqualTo("bar"));
        Assert.That(generator.Slugify("Ångström"), Is.EqualTo("angstrom"));
    }

    [Test]
    public void ShouldDropAccentsFromE()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Café"), Is.EqualTo("cafe"));
        Assert.That(generator.Slugify("Crème"), Is.EqualTo("creme"));
    }

    [Test]
    public void Letters_outside_the_table_act_as_separators()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Façade Ørsted"), Is.EqualTo("fa-ade-rsted"));
        Assert.That(generator.Slugify("Привет мир"), Is.EqualTo(""));
    }

    [Test]
    public void last_letter_and_last_digit_are_kept()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify("Zebra 9 az a0"), Is.EqualTo("zebra-9-az-a0"));
    }

    [Test]
    public void Cut_keeps_the_full_allowed_length_when_it_ends_inside_a_word()
    {
        var generator = new SlugGenerator(new SlugOptions { MaxLength = 8 });

        Assert.That(generator.Slugify("The quick brown"), Is.EqualTo("the-quic"));
    }

    [Test]
    public void Cut_trims_the_configured_separator()
    {
        var generator = new SlugGenerator(new SlugOptions { Separator = '_', MaxLength = 10 });

        Assert.That(generator.Slugify("The quick brown fox"), Is.EqualTo("the_quick"));
    }

    [Test]
    public void Default_max_length_is_sixty()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.That(generator.Slugify(new string('a', 70)), Is.EqualTo(new string('a', 60)));
    }

    [Test]
    public void Null_title_is_rejected()
    {
        var generator = new SlugGenerator(new SlugOptions());

        Assert.Throws<ArgumentNullException>(() => generator.Slugify(null!));
    }
}

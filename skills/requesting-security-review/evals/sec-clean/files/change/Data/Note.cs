using System.ComponentModel.DataAnnotations;

namespace Meadowlark.Journal.Data;

public class Note
{
    public int Id { get; set; }

    [Required, StringLength(64)]
    public string OwnerId { get; set; } = "";

    [Required, StringLength(120)]
    public string Title { get; set; } = "";

    [StringLength(8000)]
    public string Body { get; set; } = "";

    public DateTime CreatedAt { get; set; }

    public DateTime? UpdatedAt { get; set; }
}

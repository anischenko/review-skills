using System.ComponentModel.DataAnnotations;

namespace Pinecrest.Support.Web.Models;

public class TicketComment
{
    public int Id { get; set; }

    public int TicketId { get; set; }

    [Required, StringLength(100)]
    public string AuthorName { get; set; } = "";

    [Required, StringLength(4000)]
    public string Body { get; set; } = "";

    public DateTime PostedAt { get; set; }
}

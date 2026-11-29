using System.ComponentModel.DataAnnotations;

namespace Pinecrest.Support.Web.Models;

public class Ticket
{
    public int Id { get; set; }

    public int CustomerId { get; set; }

    [Required, StringLength(200)]
    public string Subject { get; set; } = "";

    public bool IsOpen { get; set; } = true;

    public DateTime CreatedAt { get; set; }

    public List<TicketComment> Comments { get; set; } = new();
}

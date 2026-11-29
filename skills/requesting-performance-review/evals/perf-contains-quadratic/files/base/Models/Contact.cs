namespace Contacts.Api.Models;

public class Contact
{
    public int Id { get; set; }
    public string Email { get; set; } = "";
    public string FullName { get; set; } = "";
    public int? CompanyId { get; set; }
    public Company? Company { get; set; }
    public DateTime CreatedUtc { get; set; }
}

public class Company
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
}

namespace Downloads.Services;

public interface ICurrentUser
{
    string Email { get; }
}

public class DemoCurrentUser : ICurrentUser
{
    public string Email => "buyer@example.com";
}

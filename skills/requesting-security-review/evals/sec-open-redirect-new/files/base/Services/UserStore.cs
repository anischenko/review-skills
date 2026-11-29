using System.Security.Cryptography;
using System.Text;

namespace HarborLearning.Portal.Services;

public class UserStore
{
    private readonly Dictionary<string, (string Hash, string Name)> _users = new(StringComparer.OrdinalIgnoreCase)
    {
        ["learner@example.com"] = (Hash("dev-only-not-a-secret"), "Learner One")
    };

    public string? Validate(string email, string password)
    {
        if (!_users.TryGetValue(email, out var entry))
        {
            return null;
        }

        var candidate = Hash(password);
        var ok = CryptographicOperations.FixedTimeEquals(
            Encoding.UTF8.GetBytes(candidate), Encoding.UTF8.GetBytes(entry.Hash));
        return ok ? entry.Name : null;
    }

    private static string Hash(string value)
    {
        return Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes("harbor:" + value)));
    }
}

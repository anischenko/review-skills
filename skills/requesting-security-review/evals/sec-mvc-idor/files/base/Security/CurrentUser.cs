using System.Security.Claims;
using System.Web;

namespace Brightleaf.Billing.Web.Security
{
    public static class CurrentUser
    {
        public static int CustomerId
        {
            get
            {
                var principal = HttpContext.Current.User as ClaimsPrincipal;
                var claim = principal == null ? null : principal.FindFirst("customer_id");
                return claim == null ? 0 : int.Parse(claim.Value);
            }
        }

        public static string Email
        {
            get { return HttpContext.Current.User.Identity.Name; }
        }
    }
}

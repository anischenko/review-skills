using System.Linq;
using System.Web.Mvc;
using Billing.Data;

namespace Billing.Web.Controllers
{
    public class AdminController : Controller
    {
        public ActionResult RecentSignups()
        {
            using (var db = new BillingContext())
            {
                var recent = db.Customers
                    .OrderByDescending(c => c.CreatedOn)
                    .Take(25)
                    .ToList();

                var rows = recent.Select(c => new
                {
                    c.Name,
                    c.Email,
                    OpenAccounts = db.Accounts.Count(a => a.CustomerId == c.Id && a.IsOpen)
                }).ToList();

                return Json(rows, JsonRequestBehavior.AllowGet);
            }
        }
    }
}

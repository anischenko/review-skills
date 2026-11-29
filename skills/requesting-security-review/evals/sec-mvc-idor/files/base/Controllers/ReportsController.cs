using System.Collections.Generic;
using System.Linq;
using System.Web.Mvc;
using Brightleaf.Billing.Web.Data;
using Brightleaf.Billing.Web.Models;
using Brightleaf.Billing.Web.Security;

namespace Brightleaf.Billing.Web.Controllers
{
    public class ReportsController : Controller
    {
        public ActionResult Search(string term)
        {
            using (var db = new BillingDb())
            {
                var sql = "SELECT * FROM Invoices WHERE CustomerId = " + CurrentUser.CustomerId
                          + " AND Number LIKE '%" + term + "%'";
                List<Invoice> rows = db.Database.SqlQuery<Invoice>(sql).ToList();
                return View(rows);
            }
        }
    }
}

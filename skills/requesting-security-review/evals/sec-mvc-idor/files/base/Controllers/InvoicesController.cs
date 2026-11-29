using System.Web.Mvc;
using Brightleaf.Billing.Web.Data;
using Brightleaf.Billing.Web.Security;

namespace Brightleaf.Billing.Web.Controllers
{
    public class InvoicesController : Controller
    {
        private readonly InvoiceRepository _invoices = new InvoiceRepository(new BillingDb());

        public ActionResult Index()
        {
            var list = _invoices.ListForCustomer(CurrentUser.CustomerId);
            return View(list);
        }

        public ActionResult Details(int id)
        {
            var invoice = _invoices.GetById(id);
            if (invoice == null || invoice.CustomerId != CurrentUser.CustomerId)
            {
                return HttpNotFound();
            }

            return View(invoice);
        }
    }
}

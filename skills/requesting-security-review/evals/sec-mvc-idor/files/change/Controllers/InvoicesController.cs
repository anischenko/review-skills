using System.Text;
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

        public ActionResult Download(int id)
        {
            var invoice = _invoices.GetById(id);
            if (invoice == null)
            {
                return HttpNotFound();
            }

            var csv = new StringBuilder();
            csv.AppendLine("number,issued,total,paid,note");
            csv.AppendLine(string.Format("{0},{1:yyyy-MM-dd},{2},{3},\"{4}\"",
                invoice.Number, invoice.IssuedOn, invoice.Total, invoice.IsPaid,
                (invoice.Note ?? string.Empty).Replace("\"", "\"\"")));

            return File(Encoding.UTF8.GetBytes(csv.ToString()), "text/csv", invoice.Number + ".csv");
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult UpdateNote(int id, string note)
        {
            var invoice = _invoices.GetById(id);
            if (invoice == null)
            {
                return HttpNotFound();
            }

            _invoices.SaveNote(invoice, note);
            return RedirectToAction("Details", new { id = id });
        }

        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult ShareStatus(int id)
        {
            var invoice = _invoices.GetById(id);
            if (invoice == null || invoice.CustomerId != CurrentUser.CustomerId)
            {
                return HttpNotFound();
            }

            var token = invoice.StatusToken ?? _invoices.IssueStatusToken(invoice);
            return Json(new { url = Url.Action("PublicStatus", "Invoices", new { token = token }, Request.Url.Scheme) });
        }

        [AllowAnonymous]
        public ActionResult PublicStatus(string token)
        {
            var invoice = _invoices.GetByStatusToken(token);
            if (invoice == null)
            {
                return HttpNotFound();
            }

            return Content(invoice.IsPaid ? "Paid" : "Open", "text/plain");
        }
    }
}

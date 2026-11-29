using System.Collections.Generic;
using System.Linq;
using Brightleaf.Billing.Web.Models;

namespace Brightleaf.Billing.Web.Data
{
    public class InvoiceRepository
    {
        private readonly BillingDb _db;

        public InvoiceRepository(BillingDb db)
        {
            _db = db;
        }

        public Invoice GetById(int id)
        {
            return _db.Invoices.FirstOrDefault(i => i.Id == id);
        }

        public List<Invoice> ListForCustomer(int customerId)
        {
            return _db.Invoices
                .Where(i => i.CustomerId == customerId)
                .OrderByDescending(i => i.IssuedOn)
                .ToList();
        }
    }
}

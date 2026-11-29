using System.Collections.Generic;
using System.Linq;
using System.Security.Cryptography;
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

        public Invoice GetByStatusToken(string token)
        {
            if (string.IsNullOrEmpty(token) || token.Length < 32)
            {
                return null;
            }

            return _db.Invoices.FirstOrDefault(i => i.StatusToken == token);
        }

        public List<Invoice> ListForCustomer(int customerId)
        {
            return _db.Invoices
                .Where(i => i.CustomerId == customerId)
                .OrderByDescending(i => i.IssuedOn)
                .ToList();
        }

        public void SaveNote(Invoice invoice, string note)
        {
            invoice.Note = note;
            _db.SaveChanges();
        }

        public string IssueStatusToken(Invoice invoice)
        {
            var bytes = new byte[32];
            using (var rng = new RNGCryptoServiceProvider())
            {
                rng.GetBytes(bytes);
            }

            invoice.StatusToken = System.BitConverter.ToString(bytes).Replace("-", string.Empty).ToLowerInvariant();
            _db.SaveChanges();
            return invoice.StatusToken;
        }
    }
}

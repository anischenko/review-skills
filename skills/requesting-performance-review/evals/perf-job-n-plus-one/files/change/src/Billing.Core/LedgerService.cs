using System;
using System.Linq;
using Billing.Data;

namespace Billing.Core
{
    public class LedgerService
    {
        public void Post(int accountId, decimal amount, DateTime postedOn)
        {
            using (var db = new BillingContext())
            {
                db.LedgerEntries.Add(new LedgerEntry
                {
                    AccountId = accountId,
                    Amount = amount,
                    PostedOn = postedOn
                });
                db.SaveChanges();
            }
        }

        public decimal GetBalance(int accountId)
        {
            using (var db = new BillingContext())
            {
                return db.LedgerEntries
                    .Where(e => e.AccountId == accountId)
                    .Select(e => (decimal?)e.Amount)
                    .Sum() ?? 0m;
            }
        }
    }
}

using System;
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
    }
}

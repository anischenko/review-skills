using System;
using System.Collections.Generic;
using System.Linq;
using Billing.Core;
using Billing.Data;

namespace Billing.Jobs
{
    public class InterestAccrualJob
    {
        private readonly LedgerService _ledger;

        public InterestAccrualJob(LedgerService ledger)
        {
            _ledger = ledger;
        }

        public void Run(DateTime asOf)
        {
            var rates = LoadRates();

            using (var db = new BillingContext())
            {
                var accounts = db.Accounts
                    .AsNoTracking()
                    .Where(a => a.IsOpen)
                    .ToList();

                foreach (var account in accounts)
                {
                    var balance = _ledger.GetBalance(account.Id);
                    if (balance <= 0m)
                    {
                        continue;
                    }

                    var interest = Math.Round(
                        balance * rates[account.Kind] / 365m, 2, MidpointRounding.AwayFromZero);
                    _ledger.Post(account.Id, interest, asOf);
                }
            }
        }

        private static Dictionary<AccountKind, decimal> LoadRates()
        {
            var rates = new Dictionary<AccountKind, decimal>();
            using (var db = new BillingContext())
            {
                foreach (AccountKind kind in Enum.GetValues(typeof(AccountKind)))
                {
                    rates[kind] = db.InterestRates.Single(r => r.Kind == kind).AnnualRate;
                }
            }
            return rates;
        }
    }
}

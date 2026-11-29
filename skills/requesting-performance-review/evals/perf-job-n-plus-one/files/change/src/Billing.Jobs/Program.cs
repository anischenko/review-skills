using System;
using Billing.Core;

namespace Billing.Jobs
{
    public static class Program
    {
        public static int Main(string[] args)
        {
            var ledger = new LedgerService();
            var job = args.Length > 0 ? args[0] : "none";
            switch (job)
            {
                case "statements":
                    Console.WriteLine("statements job is run by the mail service");
                    return 0;
                case "interest":
                    new InterestAccrualJob(ledger).Run(DateTime.UtcNow.Date);
                    return 0;
                default:
                    Console.Error.WriteLine("unknown job: " + job);
                    return 2;
            }
        }
    }
}

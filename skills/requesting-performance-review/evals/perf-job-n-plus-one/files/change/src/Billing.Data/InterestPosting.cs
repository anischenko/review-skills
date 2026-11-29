using System;

namespace Billing.Data
{
    public class InterestPosting
    {
        public long Id { get; set; }
        public int AccountId { get; set; }
        public DateTime AsOf { get; set; }
        public decimal Amount { get; set; }
    }
}

using System;
using System.Collections.Generic;

namespace Billing.Data
{
    public enum AccountKind
    {
        Savings = 0,
        Current = 1,
        Deposit = 2
    }

    public class Customer
    {
        public int Id { get; set; }
        public string Name { get; set; }
        public string Email { get; set; }
        public bool IsActive { get; set; }
        public DateTime CreatedOn { get; set; }
        public virtual ICollection<Account> Accounts { get; set; }
    }

    public class Account
    {
        public int Id { get; set; }
        public int CustomerId { get; set; }
        public AccountKind Kind { get; set; }
        public bool IsOpen { get; set; }
        public DateTime OpenedOn { get; set; }
        public virtual Customer Customer { get; set; }
    }

    public class LedgerEntry
    {
        public long Id { get; set; }
        public int AccountId { get; set; }
        public decimal Amount { get; set; }
        public DateTime PostedOn { get; set; }
    }

    public class InterestRate
    {
        public int Id { get; set; }
        public AccountKind Kind { get; set; }
        public decimal AnnualRate { get; set; }
    }
}

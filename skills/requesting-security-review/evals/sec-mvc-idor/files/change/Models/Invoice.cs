using System;
using System.ComponentModel.DataAnnotations;

namespace Brightleaf.Billing.Web.Models
{
    public class Invoice
    {
        public int Id { get; set; }

        public int CustomerId { get; set; }

        [Required, StringLength(32)]
        public string Number { get; set; }

        public decimal Total { get; set; }

        public bool IsPaid { get; set; }

        public DateTime IssuedOn { get; set; }

        [StringLength(500)]
        public string Note { get; set; }

        [StringLength(64)]
        public string StatusToken { get; set; }
    }
}

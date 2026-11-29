using System.Web.Mvc;
using Harbourline.Tracking.Data;
using Harbourline.Tracking.Services;

namespace Harbourline.Tracking.Controllers
{
    public class ShipmentsController : Controller
    {
        private readonly TrackingContext _db = new TrackingContext();
        private readonly ShipmentService _service = new ShipmentService();

        public ActionResult Details(int id)
        {
            var shipment = _db.Shipments.Find(id);
            if (shipment == null) return HttpNotFound();
            return View(_service.Summarise(shipment));
        }

        public ActionResult Summary(int id)
        {
            var shipment = _db.Shipments.Find(id);
            if (shipment == null) return HttpNotFound();
            return new CamelCaseJsonResult
            {
                Data = _service.Summarise(shipment),
                JsonRequestBehavior = JsonRequestBehavior.AllowGet
            };
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing) _db.Dispose();
            base.Dispose(disposing);
        }
    }
}

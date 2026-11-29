using System.Linq;
using System.Web.Http;
using Logistics.Data;

namespace Logistics.Web.Controllers
{
    [RoutePrefix("api/shipments")]
    public class ShipmentsController : ApiController
    {
        [HttpGet, Route("{id:long}")]
        public IHttpActionResult Get(long id)
        {
            using (var db = new LogisticsContext())
            {
                var shipment = db.Shipments.AsNoTracking().FirstOrDefault(s => s.Id == id);
                if (shipment == null)
                {
                    return NotFound();
                }
                return Ok(shipment);
            }
        }
    }
}

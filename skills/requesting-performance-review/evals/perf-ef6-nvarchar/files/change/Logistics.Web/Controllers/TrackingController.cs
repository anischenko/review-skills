using System.Web.Http;
using Logistics.Core;

namespace Logistics.Web.Controllers
{
    [RoutePrefix("api/tracking")]
    public class TrackingController : ApiController
    {
        private readonly TrackingService _tracking = new TrackingService();

        [HttpGet, Route("{number}")]
        public IHttpActionResult Get(string number)
        {
            if (string.IsNullOrWhiteSpace(number) || number.Length > 24)
            {
                return BadRequest("invalid tracking number");
            }

            var info = _tracking.Lookup(number.Trim());
            if (info == null)
            {
                return NotFound();
            }
            return Ok(info);
        }
    }
}

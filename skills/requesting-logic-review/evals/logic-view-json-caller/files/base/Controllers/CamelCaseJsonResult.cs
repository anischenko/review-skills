using System;
using System.Web.Mvc;
using Newtonsoft.Json;
using Newtonsoft.Json.Serialization;

namespace Harbourline.Tracking.Controllers
{
    public class CamelCaseJsonResult : JsonResult
    {
        private static readonly JsonSerializerSettings Settings = new JsonSerializerSettings
        {
            ContractResolver = new CamelCasePropertyNamesContractResolver()
        };

        public override void ExecuteResult(ControllerContext context)
        {
            if (context == null) throw new ArgumentNullException("context");
            var response = context.HttpContext.Response;
            response.ContentType = "application/json";
            if (Data != null)
            {
                response.Write(JsonConvert.SerializeObject(Data, Settings));
            }
        }
    }
}

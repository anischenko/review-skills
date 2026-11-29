using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Pinecrest.Support.Web.Controllers;

[Authorize]
public class AttachmentsController : Controller
{
    private readonly IWebHostEnvironment _env;

    public AttachmentsController(IWebHostEnvironment env)
    {
        _env = env;
    }

    [HttpGet]
    public IActionResult Get(string name)
    {
        var path = Path.Combine(_env.ContentRootPath, "attachments", name);
        if (!System.IO.File.Exists(path))
        {
            return NotFound();
        }

        return PhysicalFile(path, "application/octet-stream", name);
    }
}

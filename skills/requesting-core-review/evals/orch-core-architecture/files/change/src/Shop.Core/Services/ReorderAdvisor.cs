using Shop.Core.Models;

namespace Shop.Core.Services;

public class ReorderAdvisor
{
    public int SuggestedQuantity(Product product)
    {
        var pack = product.PackSize;
        if (pack <= 0)
        {
            pack = 1;
        }

        var need = product.TargetLevel - (product.OnHand + product.OnOrder);
        if (need <= 0)
        {
            return 0;
        }

        return need / pack * pack;
    }
}

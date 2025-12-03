import React from 'react';
import { useCart } from '@/contexts/CartContext';
import { Button } from '@/components/ui/button';
import { ShoppingCart } from 'lucide-react';
import { Badge } from '@/components/ui/badge';

const CartWidget = () => {
  const { totalItems, openCart } = useCart();

  return (
    <Button
      variant="ghost"
      size="sm"
      onClick={openCart}
      className="relative"
      data-testid="cart-widget-button"
    >
      <ShoppingCart className="h-5 w-5" />
      {totalItems > 0 && (
        <Badge
          className="absolute -top-1 -right-1 h-5 w-5 flex items-center justify-center p-0 bg-orange-600"
          data-testid="cart-item-count"
        >
          {totalItems}
        </Badge>
      )}
    </Button>
  );
};

export default CartWidget;

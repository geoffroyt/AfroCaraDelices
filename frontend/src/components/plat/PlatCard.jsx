import React from 'react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Plus, Leaf, Flame } from 'lucide-react';
import { useCart } from '@/contexts/CartContext';
import { toast } from 'sonner';

const PlatCard = ({ plat, restaurantId }) => {
  const { addItem } = useCart();

  const handleAddToCart = (e) => {
    e.stopPropagation();
    const success = addItem(plat);
    if (success) {
      toast.success(`${plat.name} ajouté au panier!`);
    }
  };

  return (
    <Card
      className="overflow-hidden hover:shadow-md transition-shadow"
      data-testid={`plat-card-${plat.id}`}
    >
      {/* Plat Image */}
      {plat.image_url && (
        <div className="relative h-40 w-full overflow-hidden">
          <img
            src={plat.image_url}
            alt={plat.name}
            className="w-full h-full object-cover"
          />
          {!plat.is_available && (
            <div className="absolute inset-0 bg-black/60 flex items-center justify-center">
              <span className="text-white font-semibold">Indisponible</span>
            </div>
          )}
          {plat.popular_count > 100 && (
            <Badge className="absolute top-2 right-2 bg-orange-600">
              Populaire
            </Badge>
          )}
        </div>
      )}

      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <CardTitle className="text-base leading-tight">{plat.name}</CardTitle>
            <div className="flex items-center gap-2 mt-2">
              {plat.is_vegetarian && (
                <Badge variant="outline" className="text-xs">
                  <Leaf className="h-3 w-3 mr-1 text-green-600" />
                  Végé
                </Badge>
              )}
              {plat.is_spicy && (
                <Badge variant="outline" className="text-xs">
                  <Flame className="h-3 w-3 mr-1 text-red-600" />
                  Épicé
                </Badge>
              )}
            </div>
          </div>
        </div>
      </CardHeader>

      <CardContent className="pb-3">
        <CardDescription className="text-sm line-clamp-2">
          {plat.description}
        </CardDescription>

        {plat.ingredients && plat.ingredients.length > 0 && (
          <p className="text-xs text-gray-500 mt-2 line-clamp-1">
            {plat.ingredients.join(', ')}
          </p>
        )}
      </CardContent>

      <CardFooter className="pt-3 border-t flex items-center justify-between">
        <span className="text-lg font-bold text-orange-600" data-testid={`plat-price-${plat.id}`}>
          {plat.price.toFixed(2)} €
        </span>
        <Button
          onClick={handleAddToCart}
          disabled={!plat.is_available}
          size="sm"
          className="bg-orange-600 hover:bg-orange-700"
          data-testid={`add-to-cart-${plat.id}`}
        >
          <Plus className="h-4 w-4 mr-1" />
          Ajouter
        </Button>
      </CardFooter>
    </Card>
  );
};

export default PlatCard;

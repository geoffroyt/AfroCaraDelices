import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Clock, Star, MapPin } from 'lucide-react';

const RestaurantCard = ({ restaurant }) => {
  const navigate = useNavigate();

  const handleClick = () => {
    navigate(`/client/restaurants/${restaurant.id}`);
  };

  return (
    <Card
      className="cursor-pointer hover:shadow-lg transition-shadow overflow-hidden"
      onClick={handleClick}
      data-testid={`restaurant-card-${restaurant.id}`}
    >
      {/* Restaurant Image */}
      {restaurant.image_url && (
        <div className="relative h-48 w-full overflow-hidden">
          <img
            src={restaurant.image_url}
            alt={restaurant.name}
            className="w-full h-full object-cover"
          />
          {!restaurant.is_open && (
            <div className="absolute inset-0 bg-black/60 flex items-center justify-center">
              <span className="text-white font-bold text-lg">Fermé</span>
            </div>
          )}
        </div>
      )}

      <CardHeader>
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <CardTitle className="text-lg">{restaurant.name}</CardTitle>
            <CardDescription className="mt-1 line-clamp-2">
              {restaurant.description}
            </CardDescription>
          </div>
        </div>

        {/* Categories */}
        <div className="flex flex-wrap gap-2 mt-3">
          {restaurant.categories?.slice(0, 3).map((category, index) => (
            <Badge key={index} variant="secondary" className="text-xs">
              {category}
            </Badge>
          ))}
        </div>
      </CardHeader>

      <CardContent>
        <div className="space-y-2 text-sm text-gray-600">
          {/* Rating */}
          <div className="flex items-center space-x-1">
            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
            <span className="font-medium">{restaurant.rating.toFixed(1)}</span>
            <span className="text-gray-400">({restaurant.total_reviews} avis)</span>
          </div>

          {/* Delivery Info */}
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-1">
              <Clock className="h-4 w-4" />
              <span>{restaurant.delivery_time} min</span>
            </div>
            <div className="flex items-center space-x-1">
              <span className="font-medium">{restaurant.delivery_fee.toFixed(2)} €</span>
              <span className="text-gray-400">livraison</span>
            </div>
          </div>

          {/* Location */}
          {restaurant.location?.address && (
            <div className="flex items-start space-x-1">
              <MapPin className="h-4 w-4 mt-0.5 flex-shrink-0" />
              <span className="line-clamp-1 text-xs">{restaurant.location.address}</span>
            </div>
          )}

          {/* Min Order */}
          {restaurant.min_order > 0 && (
            <div className="text-xs text-gray-500">
              Commande minimum: {restaurant.min_order.toFixed(2)} €
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
};

export default RestaurantCard;

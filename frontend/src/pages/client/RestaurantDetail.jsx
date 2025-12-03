import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { restaurantsAPI, platsAPI } from '@/services/api';
import PlatCard from '@/components/plat/PlatCard';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, Clock, Star, MapPin, Loader2 } from 'lucide-react';
import { toast } from 'sonner';

const RestaurantDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [restaurant, setRestaurant] = useState(null);
  const [plats, setPlats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('Tous');

  useEffect(() => {
    fetchRestaurantData();
  }, [id]);

  const fetchRestaurantData = async () => {
    try {
      setLoading(true);
      const [restaurantRes, platsRes] = await Promise.all([
        restaurantsAPI.getById(id),
        platsAPI.getAll({ restaurant_id: id }),
      ]);
      setRestaurant(restaurantRes.data);
      setPlats(platsRes.data);
    } catch (error) {
      console.error('Error fetching restaurant data:', error);
      toast.error('Erreur lors du chargement du restaurant');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-20">
        <Loader2 className="h-12 w-12 animate-spin text-orange-600" />
      </div>
    );
  }

  if (!restaurant) {
    return (
      <div className="text-center py-20">
        <p className="text-gray-500 text-lg">Restaurant non trouvé</p>
        <Button onClick={() => navigate('/client/explorer')} className="mt-4">
          Retour à l'exploration
        </Button>
      </div>
    );
  }

  const platCategories = ['Tous', ...new Set(plats.map((p) => p.category))];
  const filteredPlats = selectedCategory === 'Tous'
    ? plats
    : plats.filter((p) => p.category === selectedCategory);

  return (
    <div className="space-y-8" data-testid="restaurant-detail-page">
      {/* Back Button */}
      <Button
        variant="ghost"
        onClick={() => navigate('/client/explorer')}
        className="flex items-center space-x-2"
        data-testid="back-button"
      >
        <ArrowLeft className="h-4 w-4" />
        <span>Retour</span>
      </Button>

      {/* Restaurant Header */}
      <div className="bg-white rounded-lg shadow-sm overflow-hidden">
        {restaurant.image_url && (
          <div className="h-64 w-full overflow-hidden">
            <img
              src={restaurant.image_url}
              alt={restaurant.name}
              className="w-full h-full object-cover"
            />
          </div>
        )}

        <div className="p-6">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h1 className="text-3xl font-bold text-gray-900" data-testid="restaurant-name">
                {restaurant.name}
              </h1>
              <p className="text-gray-600 mt-2">{restaurant.description}</p>

              {/* Categories */}
              <div className="flex flex-wrap gap-2 mt-4">
                {restaurant.categories?.map((category, index) => (
                  <Badge key={index} variant="secondary">
                    {category}
                  </Badge>
                ))}
              </div>
            </div>

            {!restaurant.is_open && (
              <Badge variant="destructive" className="ml-4">
                Fermé
              </Badge>
            )}
          </div>

          {/* Restaurant Info */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-6 pt-6 border-t">
            <div className="flex items-center space-x-2">
              <Star className="h-5 w-5 fill-yellow-400 text-yellow-400" />
              <span className="font-medium">{restaurant.rating.toFixed(1)}</span>
              <span className="text-gray-400">({restaurant.total_reviews} avis)</span>
            </div>
            <div className="flex items-center space-x-2">
              <Clock className="h-5 w-5 text-gray-400" />
              <span>{restaurant.delivery_time} min</span>
            </div>
            <div className="flex items-center space-x-2">
              <span className="font-medium">{restaurant.delivery_fee.toFixed(2)} €</span>
              <span className="text-gray-400">livraison</span>
            </div>
          </div>

          {restaurant.location?.address && (
            <div className="flex items-start space-x-2 mt-4 text-sm text-gray-600">
              <MapPin className="h-4 w-4 mt-0.5" />
              <span>{restaurant.location.address}</span>
            </div>
          )}

          {restaurant.min_order > 0 && (
            <div className="mt-4 p-3 bg-orange-50 rounded text-sm">
              Commande minimum: {restaurant.min_order.toFixed(2)} €
            </div>
          )}
        </div>
      </div>

      {/* Menu Section */}
      <div>
        <h2 className="text-2xl font-bold mb-4">Menu</h2>

        {/* Category Filter */}
        <div className="flex flex-wrap gap-2 mb-6">
          {platCategories.map((category) => (
            <Button
              key={category}
              variant={selectedCategory === category ? 'default' : 'outline'}
              onClick={() => setSelectedCategory(category)}
              className={selectedCategory === category ? 'bg-orange-600 hover:bg-orange-700' : ''}
              data-testid={`menu-category-${category}`}
            >
              {category}
            </Button>
          ))}
        </div>

        {/* Plats Grid */}
        {filteredPlats.length === 0 ? (
          <div className="text-center py-10">
            <p className="text-gray-500">Aucun plat disponible dans cette catégorie</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="plats-grid">
            {filteredPlats.map((plat) => (
              <PlatCard key={plat.id} plat={plat} restaurantId={restaurant.id} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default RestaurantDetail;

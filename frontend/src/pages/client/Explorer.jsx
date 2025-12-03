import React, { useState, useEffect } from 'react';
import { restaurantsAPI } from '@/services/api';
import RestaurantCard from '@/components/restaurant/RestaurantCard';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Search, Loader2 } from 'lucide-react';
import { toast } from 'sonner';

const Explorer = () => {
  const [restaurants, setRestaurants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState(null);

  const categories = ['Africain', 'Sénégalais', 'Caribéen', 'Créole', 'Antillais', 'Halal', 'Grillade'];

  useEffect(() => {
    fetchRestaurants();
  }, [selectedCategory]);

  const fetchRestaurants = async () => {
    try {
      setLoading(true);
      const params = {};
      if (selectedCategory) {
        params.category = selectedCategory;
      }
      const response = await restaurantsAPI.getAll(params);
      setRestaurants(response.data);
    } catch (error) {
      console.error('Error fetching restaurants:', error);
      toast.error('Erreur lors du chargement des restaurants');
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async () => {
    try {
      setLoading(true);
      const params = { search: searchTerm };
      if (selectedCategory) {
        params.category = selectedCategory;
      }
      const response = await restaurantsAPI.getAll(params);
      setRestaurants(response.data);
    } catch (error) {
      console.error('Error searching restaurants:', error);
      toast.error('Erreur lors de la recherche');
    } finally {
      setLoading(false);
    }
  };

  const filteredRestaurants = restaurants.filter((restaurant) =>
    restaurant.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    restaurant.description.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-8" data-testid="explorer-page">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900" data-testid="explorer-title">
          Explorer les restaurants
        </h1>
        <p className="text-gray-600 mt-2">Découvrez les meilleurs restaurants africains et caribéens</p>
      </div>

      {/* Search Bar */}
      <div className="flex gap-2">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
          <Input
            type="text"
            placeholder="Rechercher un restaurant ou un plat..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            className="pl-10"
            data-testid="search-input"
          />
        </div>
        <Button
          onClick={handleSearch}
          className="bg-orange-600 hover:bg-orange-700"
          data-testid="search-button"
        >
          Rechercher
        </Button>
      </div>

      {/* Category Filter */}
      <div className="flex flex-wrap gap-2">
        <Button
          variant={selectedCategory === null ? 'default' : 'outline'}
          onClick={() => setSelectedCategory(null)}
          className={selectedCategory === null ? 'bg-orange-600 hover:bg-orange-700' : ''}
          data-testid="category-all"
        >
          Tous
        </Button>
        {categories.map((category) => (
          <Button
            key={category}
            variant={selectedCategory === category ? 'default' : 'outline'}
            onClick={() => setSelectedCategory(category)}
            className={selectedCategory === category ? 'bg-orange-600 hover:bg-orange-700' : ''}
            data-testid={`category-${category}`}
          >
            {category}
          </Button>
        ))}
      </div>

      {/* Restaurant Grid */}
      {loading ? (
        <div className="flex justify-center items-center py-20">
          <Loader2 className="h-12 w-12 animate-spin text-orange-600" />
        </div>
      ) : filteredRestaurants.length === 0 ? (
        <div className="text-center py-20">
          <p className="text-gray-500 text-lg">Aucun restaurant trouvé</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="restaurant-grid">
          {filteredRestaurants.map((restaurant) => (
            <RestaurantCard key={restaurant.id} restaurant={restaurant} />
          ))}
        </div>
      )}
    </div>
  );
};

export default Explorer;

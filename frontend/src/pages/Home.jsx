import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { ChefHat, TruckIcon, UtensilsCrossed, ArrowRight } from 'lucide-react';

const Home = () => {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  React.useEffect(() => {
    if (isAuthenticated) {
      navigate('/client/explorer');
    }
  }, [isAuthenticated, navigate]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-orange-50 to-white">
      {/* Hero Section */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20">
        <div className="text-center">
          {/* Logo qui remplit le cercle */}
          <div className="flex justify-center mb-6">
            <div className="w-32 h-34 rounded-full overflow-hidden border-4 border-white shadow-lg bg-orange-100">
              <img 
                src="/logo.jpg" 
                alt="Délices Afro-Caraïbe" 
                className="w-full h-full object-cover"
                data-testid="logo-image"
              />
            </div>
          </div>
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6" data-testid="home-title">
            Délices Afro-Caraïbe
          </h1>
          <p className="text-xl md:text-2xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Savourez l'authenticité de la cuisine africaine et caribéenne, livrée directement chez vous
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/login" data-testid="get-started-button">
              <Button size="lg" className="bg-orange-600 hover:bg-orange-700 text-lg px-8">
                Commander maintenant
                <ArrowRight className="ml-2 h-5 w-5" />
              </Button>
            </Link>
          </div>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 mt-20">
          <div className="text-center p-6 bg-white rounded-lg shadow-sm" data-testid="feature-restaurants">
            <div className="w-20 h-20 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-4 border-4 border-white shadow-md">
              <UtensilsCrossed className="h-10 w-10 text-orange-600" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Restaurants authentiques</h3>
            <p className="text-gray-600">
              Découvrez une sélection de restaurants spécialisés en cuisine africaine et caribéenne
            </p>
          </div>

          <div className="text-center p-6 bg-white rounded-lg shadow-sm" data-testid="feature-delivery">
            <div className="w-20 h-20 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-4 border-4 border-white shadow-md">
              <TruckIcon className="h-10 w-10 text-orange-600" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Livraison rapide</h3>
            <p className="text-gray-600">
              Vos plats préférés livrés chauds et frais en 30-40 minutes
            </p>
          </div>

          <div className="text-center p-6 bg-white rounded-lg shadow-sm" data-testid="feature-quality">
            <div className="w-20 h-20 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-4 border-4 border-white shadow-md">
              <ChefHat className="h-10 w-10 text-orange-600" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Qualité garantie</h3>
            <p className="text-gray-600">
              Des plats préparés avec des ingrédients frais et authentiques
            </p>
          </div>
        </div>

        {/* Popular Cuisines */}
        <div className="mt-20">
          <h2 className="text-3xl font-bold text-center mb-10">Cuisines populaires</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { name: 'Sénégalais', emoji: '🍛' },
              { name: 'Ivoirien', emoji: '🥘' },
              { name: 'Caribéen', emoji: '🍤' },
              { name: 'Antillais', emoji: '🍗' },
            ].map((cuisine) => (
              <div
                key={cuisine.name}
                className="p-6 bg-white rounded-lg shadow-sm text-center hover:shadow-md transition-shadow cursor-pointer"
              >
                <div className="text-4xl mb-2">{cuisine.emoji}</div>
                <p className="font-medium">{cuisine.name}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-8 mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p>© 2025 Délices Afro-Caraïbe. Tous droits réservés.</p>
        </div>
      </footer>
    </div>
  );
};

export default Home;
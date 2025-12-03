import React, { useState, useEffect } from 'react';
import axios from 'axios';

const TestAPI = () => {
  const [backendStatus, setBackendStatus] = useState(null);
  const [restaurants, setRestaurants] = useState([]);
  const [plats, setPlats] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000';

  useEffect(() => {
    testBackendConnection();
  }, []);

  const testBackendConnection = async () => {
    setLoading(true);
    setError(null);

    try {
      // Test 1: Connexion de base
      console.log('Testing backend at:', BACKEND_URL);
      const rootResponse = await axios.get(`${BACKEND_URL}/`);
      setBackendStatus(rootResponse.data);
      console.log('Backend root response:', rootResponse.data);

      // Test 2: Route health
      const healthResponse = await axios.get(`${BACKEND_URL}/health`);
      console.log('Backend health response:', healthResponse.data);

      // Test 3: Route restaurants
      const restaurantsResponse = await axios.get(`${BACKEND_URL}/restaurants/test`);
      setRestaurants(restaurantsResponse.data.restaurants || []);
      console.log('Restaurants response:', restaurantsResponse.data);

      // Test 4: Route plats
      const platsResponse = await axios.get(`${BACKEND_URL}/plats/test`);
      setPlats(platsResponse.data.plats || []);
      console.log('Plats response:', platsResponse.data);

      setLoading(false);
    } catch (err) {
      console.error('Error testing backend:', err);
      setError(err.message);
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold mb-6 text-gray-800">
          Test de Communication Backend-Frontend
        </h1>

        {/* Configuration */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4 text-gray-700">Configuration</h2>
          <div className="space-y-2">
            <p><strong>URL Backend:</strong> {BACKEND_URL}</p>
            <p><strong>Environnement:</strong> {import.meta.env.MODE}</p>
          </div>
        </div>

        {/* Loading */}
        {loading && (
          <div className="bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded mb-6">
            <p>Test de connexion en cours...</p>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-6">
            <p><strong>Erreur:</strong> {error}</p>
            <p className="mt-2">Vérifiez que le backend est démarré sur {BACKEND_URL}</p>
          </div>
        )}

        {/* Backend Status */}
        {backendStatus && (
          <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded mb-6">
            <h3 className="font-semibold mb-2">✅ Connexion Backend Réussie</h3>
            <pre className="bg-white p-3 rounded text-sm overflow-auto">
              {JSON.stringify(backendStatus, null, 2)}
            </pre>
          </div>
        )}

        {/* Restaurants */}
        {restaurants.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <h2 className="text-xl font-semibold mb-4 text-gray-700">
              Restaurants (Test)
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {restaurants.map((restaurant) => (
                <div
                  key={restaurant.id}
                  className="border border-gray-200 rounded-lg p-4"
                >
                  <h3 className="font-semibold text-lg">{restaurant.nom}</h3>
                  <p className="text-gray-600 text-sm">{restaurant.description}</p>
                  <p className="mt-2">
                    <span
                      className={`inline-block px-2 py-1 rounded text-xs ${
                        restaurant.ouvert
                          ? 'bg-green-200 text-green-800'
                          : 'bg-red-200 text-red-800'
                      }`}
                    >
                      {restaurant.ouvert ? 'Ouvert' : 'Fermé'}
                    </span>
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Plats */}
        {plats.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <h2 className="text-xl font-semibold mb-4 text-gray-700">
              Plats (Test)
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {plats.map((plat) => (
                <div
                  key={plat.id}
                  className="border border-gray-200 rounded-lg p-4"
                >
                  <h3 className="font-semibold text-lg">{plat.nom}</h3>
                  <p className="text-gray-600">Prix: {plat.prix.toFixed(2)} €</p>
                  <p className="mt-2">
                    <span
                      className={`inline-block px-2 py-1 rounded text-xs ${
                        plat.disponible
                          ? 'bg-green-200 text-green-800'
                          : 'bg-red-200 text-red-800'
                      }`}
                    >
                      {plat.disponible ? 'Disponible' : 'Indisponible'}
                    </span>
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Retry Button */}
        <div className="text-center">
          <button
            onClick={testBackendConnection}
            className="bg-blue-500 hover:bg-blue-600 text-white font-semibold py-2 px-6 rounded-lg transition"
          >
            Retester la connexion
          </button>
        </div>
      </div>
    </div>
  );
};

export default TestAPI;

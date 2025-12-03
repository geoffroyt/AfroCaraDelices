import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import { restaurantsAPI, platsAPI } from '@/services/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Loader2, Plus, Edit, Trash2 } from 'lucide-react';
import { toast } from 'sonner';

const MenuManagement = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [restaurant, setRestaurant] = useState(null);
  const [plats, setPlats] = useState([]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      // Get restaurant
      const restaurantsRes = await restaurantsAPI.getAll();
      const myRestaurant = restaurantsRes.data.find(r => r.owner_id === user?.id);
      
      if (myRestaurant) {
        setRestaurant(myRestaurant);
        
        // Get plats
        const platsRes = await platsAPI.getAll({ restaurant_id: myRestaurant.id });
        setPlats(platsRes.data);
      }
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleToggleAvailable = async (platId) => {
    try {
      await platsAPI.toggleAvailable(platId);
      toast.success('Disponibilité mise à jour');
      fetchData();
    } catch (error) {
      console.error('Error toggling availability:', error);
      toast.error('Erreur lors de la mise à jour');
    }
  };

  const handleDelete = async (platId) => {
    if (!window.confirm('Êtes-vous sûr de vouloir supprimer ce plat?')) {
      return;
    }
    
    try {
      await platsAPI.delete(platId);
      toast.success('Plat supprimé');
      fetchData();
    } catch (error) {
      console.error('Error deleting plat:', error);
      toast.error('Erreur lors de la suppression');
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
        <p className="text-gray-500 text-lg">Aucun restaurant trouvé</p>
      </div>
    );
  }

  // Group plats by category
  const platsByCategory = plats.reduce((acc, plat) => {
    const category = plat.category || 'Autre';
    if (!acc[category]) {
      acc[category] = [];
    }
    acc[category].push(plat);
    return acc;
  }, {});

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Gestion du Menu</h1>
          <p className="text-gray-600 mt-2">{restaurant.name}</p>
        </div>
        <Button className="bg-orange-600 hover:bg-orange-700" onClick={() => navigate('/restaurateur/menu/add')}>
          <Plus className="h-4 w-4 mr-2" />
          Ajouter un plat
        </Button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Total plats</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{plats.length}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Disponibles</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {plats.filter(p => p.is_available).length}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium">Catégories</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{Object.keys(platsByCategory).length}</div>
          </CardContent>
        </Card>
      </div>

      {/* Menu by category */}
      {Object.keys(platsByCategory).length === 0 ? (
        <Card>
          <CardContent className="py-20 text-center">
            <p className="text-gray-500 text-lg">Aucun plat dans votre menu</p>
            <p className="text-sm text-gray-400 mt-2">Ajoutez des plats pour commencer</p>
          </CardContent>
        </Card>
      ) : (
        Object.entries(platsByCategory).map(([category, categoryPlats]) => (
          <Card key={category}>
            <CardHeader>
              <CardTitle>{category}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {categoryPlats.map((plat) => (
                  <div key={plat.id} className="flex items-start space-x-4 p-4 border rounded-lg">
                    {plat.image_url && (
                      <img
                        src={plat.image_url}
                        alt={plat.name}
                        className="w-24 h-24 object-cover rounded-md"
                      />
                    )}
                    <div className="flex-1">
                      <div className="flex items-start justify-between">
                        <div>
                          <h4 className="font-medium text-lg">{plat.name}</h4>
                          <p className="text-sm text-gray-600 mt-1">{plat.description}</p>
                          <div className="flex items-center gap-2 mt-2">
                            {plat.is_vegetarian && (
                              <Badge variant="outline" className="text-xs">Végé</Badge>
                            )}
                            {plat.is_vegan && (
                              <Badge variant="outline" className="text-xs">Vegan</Badge>
                            )}
                            {plat.is_spicy && (
                              <Badge variant="outline" className="text-xs">Épicé</Badge>
                            )}
                          </div>
                        </div>
                        <div className="text-right">
                          <p className="text-lg font-bold text-orange-600">{plat.price.toFixed(2)} €</p>
                          <p className="text-xs text-gray-500 mt-1">{plat.popular_count} ventes</p>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2 mt-4">
                        <Button
                          variant={plat.is_available ? 'default' : 'outline'}
                          size="sm"
                          onClick={() => handleToggleAvailable(plat.id)}
                          className={plat.is_available ? 'bg-green-600 hover:bg-green-700' : ''}
                        >
                          {plat.is_available ? 'Disponible' : 'Indisponible'}
                        </Button>
                        <Button variant="ghost" size="sm" disabled>
                          <Edit className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleDelete(plat.id)}
                          className="text-red-600 hover:text-red-700 hover:bg-red-50"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        ))
      )}
    </div>
  );
};

export default MenuManagement;

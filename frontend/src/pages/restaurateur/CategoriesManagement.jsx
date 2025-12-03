import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, Plus, Trash2, AlertCircle } from 'lucide-react';
import { toast } from 'sonner';
import { categoriesAPI, restaurantsAPI } from '@/services/api';
import { useAuth } from '@/contexts/AuthContext';

const CategoriesManagement = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [restaurant, setRestaurant] = useState(null);
  const [categories, setCategories] = useState([]);
  const [newCategoryName, setNewCategoryName] = useState('');
  const [adding, setAdding] = useState(false);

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
        
        // Get categories
        const categoriesRes = await categoriesAPI.getAll(myRestaurant.id);
        setCategories(categoriesRes.data);
      }
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!newCategoryName.trim()) {
      toast.error('Veuillez entrer un nom de catégorie');
      return;
    }

    try {
      setAdding(true);
      await categoriesAPI.create({
        name: newCategoryName.trim(),
        restaurant_id: restaurant.id
      });
      toast.success('Catégorie ajoutée');
      setNewCategoryName('');
      fetchData();
    } catch (error) {
      console.error('Error adding category:', error);
      toast.error(error.response?.data?.detail || 'Erreur lors de l\'ajout');
    } finally {
      setAdding(false);
    }
  };

  const handleDelete = async (categoryId) => {
    if (!window.confirm('Supprimer cette catégorie? Les plats utilisant cette catégorie devront être mis à jour.')) {
      return;
    }

    try {
      await categoriesAPI.delete(categoryId);
      toast.success('Catégorie supprimée');
      fetchData();
    } catch (error) {
      console.error('Error deleting category:', error);
      toast.error(error.response?.data?.detail || 'Erreur lors de la suppression');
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
      <Alert variant="destructive">
        <AlertCircle className="h-4 w-4" />
        <AlertDescription>Aucun restaurant trouvé</AlertDescription>
      </Alert>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Gestion des Catégories</h1>
        <p className="text-gray-600 mt-2">Gérez les catégories de plats de votre restaurant</p>
      </div>

      {/* Add Category Form */}
      <Card>
        <CardHeader>
          <CardTitle>Ajouter une catégorie</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleAdd} className="flex gap-3">
            <div className="flex-1">
              <Input
                placeholder="Nom de la catégorie (ex: Grillades, Salades...)"
                value={newCategoryName}
                onChange={(e) => setNewCategoryName(e.target.value)}
                disabled={adding}
              />
            </div>
            <Button type="submit" disabled={adding} className="bg-orange-600 hover:bg-orange-700">
              {adding ? (
                <>
                  <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                  Ajout...
                </>
              ) : (
                <>
                  <Plus className="h-4 w-4 mr-2" />
                  Ajouter
                </>
              )}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Categories List */}
      <Card>
        <CardHeader>
          <CardTitle>Catégories existantes ({categories.length})</CardTitle>
        </CardHeader>
        <CardContent>
          {categories.length === 0 ? (
            <p className="text-gray-500 text-center py-8">
              Aucune catégorie. Commencez par en ajouter une !
            </p>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              {categories.map((category) => (
                <div
                  key={category.id}
                  className="flex items-center justify-between p-3 border rounded-lg hover:bg-gray-50 transition"
                >
                  <div className="flex items-center space-x-3">
                    <Badge variant="outline" className="text-orange-600 border-orange-600">
                      {category.name}
                    </Badge>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleDelete(category.id)}
                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default CategoriesManagement;

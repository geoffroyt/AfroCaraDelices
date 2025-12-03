import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, Upload, X, AlertCircle, CheckCircle2, Plus } from 'lucide-react';
import { toast } from 'sonner';
import axios from 'axios';
import { categoriesAPI } from '@/services/api';

const apiClient = axios.create({
  baseURL: `${import.meta.env.VITE_BACKEND_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

const CATEGORIES = [
  'Entrées',
  'Plats principaux',
  'Accompagnements',
  'Desserts',
  'Boissons',
  'Spécialités',
];

const ALLERGENS = [
  { id: 'gluten', label: '🌾 Gluten' },
  { id: 'lactose', label: '🥛 Lactose' },
  { id: 'nuts', label: '🥜 Fruits à coque' },
  { id: 'eggs', label: '🥚 Œufs' },
  { id: 'fish', label: '🐟 Poisson' },
  { id: 'shellfish', label: '🦐 Crustacés' },
  { id: 'soy', label: '🌱 Soja' },
  { id: 'sesame', label: 'Sésame' },
];

const AddPlatForm = ({ restaurantId: propRestaurantId, onSuccess, onCancel }) => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);
  const [categories, setCategories] = useState([]);
  const [loadingCategories, setLoadingCategories] = useState(true);
  const [showNewCategoryInput, setShowNewCategoryInput] = useState(false);
  const [newCategoryName, setNewCategoryName] = useState('');
  const [restaurantId, setRestaurantId] = useState(propRestaurantId || null);
  const [loadingRestaurant, setLoadingRestaurant] = useState(!propRestaurantId);

  const [formData, setFormData] = useState({
    name: '',
    description: '',
    price: '',
    category: '',
    image_url: '',
    allergens: [],
    is_available: true,
    preparation_time: '',
  });

  useEffect(() => {
    // Fetch restaurant if not provided as prop
    if (!propRestaurantId) {
      fetchRestaurant();
    }
  }, [propRestaurantId]);

  useEffect(() => {
    if (restaurantId) {
      fetchCategories();
    }
  }, [restaurantId]);

  const fetchRestaurant = async () => {
    try {
      setLoadingRestaurant(true);
      const user = JSON.parse(localStorage.getItem('user'));
      const response = await apiClient.get('/restaurants');
      const myRestaurant = response.data.find(r => r.owner_id === user?.id);
      
      if (myRestaurant) {
        setRestaurantId(myRestaurant.id);
      } else {
        setError('Aucun restaurant trouvé pour votre compte');
      }
    } catch (error) {
      console.error('Error fetching restaurant:', error);
      setError('Erreur lors du chargement du restaurant');
    } finally {
      setLoadingRestaurant(false);
    }
  };

  const fetchCategories = async () => {
    try {
      setLoadingCategories(true);
      const response = await categoriesAPI.getAll(restaurantId);
      setCategories(response.data || []);
    } catch (error) {
      console.error('Error fetching categories:', error);
      toast.error('Erreur lors du chargement des catégories');
    } finally {
      setLoadingCategories(false);
    }
  };

  const handleAddCategory = async () => {
    if (!newCategoryName.trim()) {
      toast.error('Veuillez entrer un nom de catégorie');
      return;
    }

    try {
      await categoriesAPI.create({
        name: newCategoryName.trim(),
        restaurant_id: restaurantId
      });
      toast.success('Catégorie ajoutée avec succès');
      setNewCategoryName('');
      setShowNewCategoryInput(false);
      await fetchCategories();
    } catch (error) {
      console.error('Error adding category:', error);
      toast.error(error.response?.data?.detail || 'Erreur lors de l\'ajout de la catégorie');
    }
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
    setError(null);
  };

  const handleCategoryChange = (value) => {
    setFormData(prev => ({ ...prev, category: value }));
  };

  const handleAllergenToggle = (allergenId) => {
    setFormData(prev => ({
      ...prev,
      allergens: prev.allergens.includes(allergenId)
        ? prev.allergens.filter(a => a !== allergenId)
        : [...prev.allergens, allergenId]
    }));
  };

  const handleImageUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Check file size (5MB max)
    if (file.size > 5 * 1024 * 1024) {
      toast.error('La taille du fichier ne doit pas dépasser 5MB');
      return;
    }

    // Check file type
    if (!file.type.startsWith('image/')) {
      toast.error('Veuillez sélectionner une image');
      return;
    }

    try {
      setUploading(true);
      const formData = new FormData();
      formData.append('file', file);

      const response = await axios.post(
        `${import.meta.env.VITE_BACKEND_URL}/api/upload/image`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
            Authorization: `Bearer ${localStorage.getItem('access_token')}`
          }
        }
      );

      setFormData(prev => ({ ...prev, image_url: response.data.url }));
      setImagePreview(URL.createObjectURL(file));
      toast.success('Image téléchargée avec succès');
    } catch (error) {
      console.error('Error uploading image:', error);
      toast.error('Erreur lors du téléchargement de l\'image');
    } finally {
      setUploading(false);
    }
  };

  const handleRemoveImage = () => {
    setFormData(prev => ({ ...prev, image_url: '' }));
    setImagePreview(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      // Validate
      if (!formData.name || !formData.description || !formData.price || !formData.category) {
        setError('Veuillez remplir tous les champs obligatoires');
        setLoading(false);
        return;
      }

      const price = parseFloat(formData.price);
      if (isNaN(price) || price <= 0) {
        setError('Le prix doit être un nombre positif');
        setLoading(false);
        return;
      }

      // Prepare data
      const platData = {
        name: formData.name,
        description: formData.description,
        price: price,
        category: formData.category,
        image_url: formData.image_url || null,
        allergens: formData.allergens,
        is_available: formData.is_available,
        preparation_time: formData.preparation_time ? parseInt(formData.preparation_time) : null,
        restaurant_id: restaurantId,
        ingredients: [], // Can be enhanced later
        is_vegetarian: false,
        is_vegan: false,
        is_spicy: false,
      };

      await apiClient.post('/plats', platData);
      toast.success('Plat ajouté avec succès!');
      
      if (onSuccess) {
        onSuccess();
      } else {
        navigate('/restaurateur/menu');
      }
    } catch (err) {
      console.error('Error adding plat:', err);
      setError(err.response?.data?.detail || 'Erreur lors de l\'ajout du plat');
      toast.error('Erreur lors de l\'ajout du plat');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      {loadingRestaurant ? (
        <Card>
          <CardContent className="py-20">
            <div className="flex flex-col items-center justify-center">
              <Loader2 className="h-12 w-12 animate-spin text-orange-600 mb-4" />
              <p className="text-gray-600">Chargement du restaurant...</p>
            </div>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Ajouter un nouveau plat</CardTitle>
          </CardHeader>
          <CardContent>
          {error && (
            <Alert variant="destructive" className="mb-6">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Nom du plat */}
            <div className="space-y-2">
              <Label htmlFor="name">Nom du plat *</Label>
              <Input
                id="name"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="Ex: Poulet Yassa"
                required
              />
            </div>

            {/* Description */}
            <div className="space-y-2">
              <Label htmlFor="description">Description *</Label>
              <Textarea
                id="description"
                name="description"
                value={formData.description}
                onChange={handleChange}
                placeholder="Décrivez votre plat..."
                rows={4}
                required
              />
            </div>

            {/* Prix et Catégorie */}
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label htmlFor="price">Prix (€) *</Label>
                <Input
                  id="price"
                  name="price"
                  type="number"
                  step="0.01"
                  min="0"
                  value={formData.price}
                  onChange={handleChange}
                  placeholder="12.50"
                  required
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="category">Catégorie *</Label>
                {loadingCategories ? (
                  <div className="flex items-center justify-center p-2 border rounded">
                    <Loader2 className="h-4 w-4 animate-spin mr-2" />
                    <span className="text-sm">Chargement...</span>
                  </div>
                ) : (
                  <>
                    <Select value={formData.category} onValueChange={handleCategoryChange}>
                      <SelectTrigger>
                        <SelectValue placeholder="Sélectionner une catégorie..." />
                      </SelectTrigger>
                      <SelectContent>
                        {categories.map((cat) => (
                          <SelectItem key={cat.id} value={cat.name}>
                            {cat.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                    
                    {/* Add new category inline */}
                    {showNewCategoryInput ? (
                      <div className="flex gap-2 mt-2">
                        <Input
                          placeholder="Nouvelle catégorie..."
                          value={newCategoryName}
                          onChange={(e) => setNewCategoryName(e.target.value)}
                          onKeyPress={(e) => {
                            if (e.key === 'Enter') {
                              e.preventDefault();
                              handleAddCategory();
                            }
                          }}
                        />
                        <Button type="button" size="sm" onClick={handleAddCategory}>
                          <CheckCircle2 className="h-4 w-4" />
                        </Button>
                        <Button type="button" size="sm" variant="outline" onClick={() => {
                          setShowNewCategoryInput(false);
                          setNewCategoryName('');
                        }}>
                          <X className="h-4 w-4" />
                        </Button>
                      </div>
                    ) : (
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => setShowNewCategoryInput(true)}
                        className="mt-2 w-full"
                      >
                        <Plus className="h-4 w-4 mr-2" />
                        Ajouter une catégorie
                      </Button>
                    )}
                  </>
                )}
              </div>
            </div>

            {/* Temps de préparation */}
            <div className="space-y-2">
              <Label htmlFor="preparation_time">Temps de préparation (minutes)</Label>
              <Input
                id="preparation_time"
                name="preparation_time"
                type="number"
                min="0"
                value={formData.preparation_time}
                onChange={handleChange}
                placeholder="30"
              />
            </div>

            {/* Image Upload */}
            <div className="space-y-2">
              <Label>Image du plat</Label>
              {imagePreview || formData.image_url ? (
                <div className="relative">
                  <img
                    src={imagePreview || formData.image_url}
                    alt="Preview"
                    className="w-full h-48 object-cover rounded-lg"
                  />
                  <Button
                    type="button"
                    variant="destructive"
                    size="sm"
                    className="absolute top-2 right-2"
                    onClick={handleRemoveImage}
                  >
                    <X className="h-4 w-4" />
                  </Button>
                </div>
              ) : (
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-orange-500 transition cursor-pointer">
                  <input
                    type="file"
                    id="image"
                    accept="image/*"
                    onChange={handleImageUpload}
                    className="hidden"
                    disabled={uploading}
                  />
                  <label htmlFor="image" className="cursor-pointer">
                    {uploading ? (
                      <Loader2 className="h-12 w-12 text-gray-400 mx-auto animate-spin" />
                    ) : (
                      <Upload className="h-12 w-12 text-gray-400 mx-auto" />
                    )}
                    <p className="mt-2 text-sm text-gray-600">
                      {uploading ? 'Téléchargement...' : 'Cliquez pour télécharger une image'}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">PNG, JPG, GIF jusqu'à 5MB</p>
                  </label>
                </div>
              )}
            </div>

            {/* Allergènes */}
            <div className="space-y-2">
              <Label>Allergènes</Label>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                {ALLERGENS.map((allergen) => (
                  <label
                    key={allergen.id}
                    className={`flex items-center space-x-2 p-2 border rounded-lg cursor-pointer transition ${
                      formData.allergens.includes(allergen.id)
                        ? 'bg-orange-50 border-orange-500'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={formData.allergens.includes(allergen.id)}
                      onChange={() => handleAllergenToggle(allergen.id)}
                      className="rounded"
                    />
                    <span className="text-sm">{allergen.label}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Disponibilité */}
            <div className="flex items-center space-x-2">
              <input
                type="checkbox"
                id="is_available"
                name="is_available"
                checked={formData.is_available}
                onChange={handleChange}
                className="rounded"
              />
              <Label htmlFor="is_available" className="cursor-pointer">
                Plat disponible immédiatement
              </Label>
            </div>

            {/* Action Buttons */}
            <div className="flex space-x-3 pt-4">
              <Button type="submit" disabled={loading || uploading} className="bg-orange-600 hover:bg-orange-700">
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Ajout en cours...
                  </>
                ) : (
                  <>
                    <CheckCircle2 className="h-4 w-4 mr-2" />
                    Ajouter le plat
                  </>
                )}
              </Button>
              <Button type="button" variant="outline" onClick={onCancel || (() => navigate('/restaurateur/menu'))}>
                Annuler
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
      )}
    </div>
  );
};

export default AddPlatForm;

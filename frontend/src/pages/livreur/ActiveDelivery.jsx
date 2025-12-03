import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { livraisonsAPI, commandesAPI } from '@/services/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Loader2, MapPin, Phone, Navigation, CheckCircle } from 'lucide-react';
import { toast } from 'sonner';

const ActiveDelivery = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [delivery, setDelivery] = useState(null);
  const [order, setOrder] = useState(null);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  useEffect(() => {
    fetchActiveDelivery();
    // Refresh every 10 seconds
    const interval = setInterval(fetchActiveDelivery, 10000);
    return () => clearInterval(interval);
  }, []);

  const fetchActiveDelivery = async () => {
    try {
      setLoading(true);
      const response = await livraisonsAPI.getAll({ livreur_id: user?.id });
      
      // Find active delivery (acceptee or en_cours)
      const active = response.data.find(
        d => d.status === 'acceptee' || d.status === 'en_cours'
      );
      
      if (active) {
        setDelivery(active);
        
        // Get order details
        try {
          const orderRes = await commandesAPI.getById(active.commande_id);
          setOrder(orderRes.data);
        } catch (error) {
          console.error('Error fetching order:', error);
        }
      } else {
        setDelivery(null);
        setOrder(null);
      }
    } catch (error) {
      console.error('Error fetching active delivery:', error);
      toast.error('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleStartDelivery = async () => {
    try {
      setUpdatingStatus(true);
      await livraisonsAPI.updateStatus(delivery.id, 'en_cours');
      toast.success('Livraison démarrée!');
      fetchActiveDelivery();
    } catch (error) {
      console.error('Error starting delivery:', error);
      toast.error('Erreur lors du démarrage');
    } finally {
      setUpdatingStatus(false);
    }
  };

  const handleCompleteDelivery = async () => {
    if (!window.confirm('Confirmer la livraison comme complétée?')) {
      return;
    }

    try {
      setUpdatingStatus(true);
      await livraisonsAPI.updateStatus(delivery.id, 'livree');
      toast.success('Livraison complétée!');
      fetchActiveDelivery();
    } catch (error) {
      console.error('Error completing delivery:', error);
      toast.error('Erreur lors de la finalisation');
    } finally {
      setUpdatingStatus(false);
    }
  };

  const openInMaps = () => {
    if (delivery) {
      const destination = encodeURIComponent(delivery.delivery_address);
      const url = `https://www.google.com/maps/dir/?api=1&destination=${destination}`;
      window.open(url, '_blank');
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      acceptee: 'bg-blue-100 text-blue-800',
      en_cours: 'bg-purple-100 text-purple-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusLabel = (status) => {
    const labels = {
      acceptee: 'Acceptée',
      en_cours: 'En cours',
    };
    return labels[status] || status;
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-20">
        <Loader2 className="h-12 w-12 animate-spin text-orange-600" />
      </div>
    );
  }

  if (!delivery) {
    return (
      <div className="space-y-8">
        <h1 className="text-3xl font-bold text-gray-900">Livraison en cours</h1>
        <Card>
          <CardContent className="py-20 text-center">
            <CheckCircle className="h-16 w-16 mx-auto text-gray-300 mb-4" />
            <p className="text-gray-500 text-lg">Aucune livraison en cours</p>
            <p className="text-sm text-gray-400 mt-2">Acceptez une livraison pour commencer</p>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Livraison en cours</h1>
          <p className="text-gray-600 mt-2">Livraison #{delivery.id.slice(0, 8)}</p>
        </div>
        <Badge className={getStatusColor(delivery.status)} style={{ fontSize: '14px', padding: '8px 16px' }}>
          {getStatusLabel(delivery.status)}
        </Badge>
      </div>

      {/* Main Card */}
      <Card className="border-orange-200">
        <CardHeader>
          <CardTitle>Détails de la livraison</CardTitle>
          <CardDescription>
            Créée le {new Date(delivery.created_at).toLocaleString('fr-FR')}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          {/* Order Details */}
          {order && (
            <div className="p-4 bg-orange-50 rounded-lg">
              <h3 className="font-semibold text-gray-900 mb-3">Commande</h3>
              <div className="space-y-2">
                {order.items.map((item, index) => (
                  <div key={index} className="flex justify-between text-sm">
                    <span>{item.quantity}x {item.plat_name}</span>
                    <span className="font-medium">{item.subtotal.toFixed(2)} €</span>
                  </div>
                ))}
              </div>
              <div className="flex justify-between font-bold text-orange-600 mt-3 pt-3 border-t border-orange-200">
                <span>Total</span>
                <span>{order.total_price.toFixed(2)} €</span>
              </div>
              {order.notes && (
                <div className="mt-3 pt-3 border-t border-orange-200">
                  <p className="text-xs text-gray-600">Instructions:</p>
                  <p className="text-sm">{order.notes}</p>
                </div>
              )}
            </div>
          )}

          {/* Addresses */}
          <div className="space-y-4">
            <div className="flex items-start space-x-3 p-4 bg-green-50 rounded-lg">
              <MapPin className="h-6 w-6 text-green-600 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-sm font-medium text-green-800">Point de récupération</p>
                <p className="text-gray-900 mt-1">{delivery.pickup_address}</p>
              </div>
            </div>

            <div className="flex items-start space-x-3 p-4 bg-orange-50 rounded-lg">
              <MapPin className="h-6 w-6 text-orange-600 mt-0.5 flex-shrink-0" />
              <div className="flex-1">
                <p className="text-sm font-medium text-orange-800">Adresse de livraison</p>
                <p className="text-gray-900 mt-1">{delivery.delivery_address}</p>
              </div>
            </div>
          </div>

          {/* Stats */}
          {(delivery.distance_km || delivery.estimated_time_minutes) && (
            <div className="grid grid-cols-2 gap-4">
              {delivery.distance_km && (
                <div className="p-4 border rounded-lg text-center">
                  <p className="text-2xl font-bold">{delivery.distance_km.toFixed(1)} km</p>
                  <p className="text-sm text-gray-600">Distance</p>
                </div>
              )}
              {delivery.estimated_time_minutes && (
                <div className="p-4 border rounded-lg text-center">
                  <p className="text-2xl font-bold">{delivery.estimated_time_minutes} min</p>
                  <p className="text-sm text-gray-600">Temps estimé</p>
                </div>
              )}
            </div>
          )}

          {/* Actions */}
          <div className="space-y-3 pt-4 border-t">
            <Button
              onClick={openInMaps}
              variant="outline"
              className="w-full"
              size="lg"
            >
              <Navigation className="h-5 w-5 mr-2" />
              Ouvrir dans Google Maps
            </Button>

            {delivery.status === 'acceptee' && (
              <Button
                onClick={handleStartDelivery}
                disabled={updatingStatus}
                className="w-full bg-blue-600 hover:bg-blue-700"
                size="lg"
              >
                {updatingStatus ? (
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                ) : null}
                Démarrer la livraison
              </Button>
            )}

            {delivery.status === 'en_cours' && (
              <Button
                onClick={handleCompleteDelivery}
                disabled={updatingStatus}
                className="w-full bg-green-600 hover:bg-green-700"
                size="lg"
              >
                {updatingStatus ? (
                  <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                ) : (
                  <CheckCircle className="h-5 w-5 mr-2" />
                )}
                Marquer comme livrée
              </Button>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default ActiveDelivery;

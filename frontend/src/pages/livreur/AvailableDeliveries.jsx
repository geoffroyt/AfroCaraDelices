import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { livraisonsAPI, commandesAPI } from '@/services/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Loader2, MapPin, Clock, Package } from 'lucide-react';
import { toast } from 'sonner';

const AvailableDeliveries = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [deliveries, setDeliveries] = useState([]);
  const [acceptingId, setAcceptingId] = useState(null);

  useEffect(() => {
    fetchAvailableDeliveries();
    // Refresh every 30 seconds
    const interval = setInterval(fetchAvailableDeliveries, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchAvailableDeliveries = async () => {
    try {
      setLoading(true);
      const response = await livraisonsAPI.getAvailable();
      
      // Get order details for each delivery
      const deliveriesWithOrders = await Promise.all(
        response.data.map(async (delivery) => {
          try {
            const orderRes = await commandesAPI.getById(delivery.commande_id);
            return { ...delivery, order: orderRes.data };
          } catch (error) {
            return delivery;
          }
        })
      );
      
      setDeliveries(deliveriesWithOrders);
    } catch (error) {
      console.error('Error fetching deliveries:', error);
      toast.error('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleAccept = async (deliveryId) => {
    if (!user?.id) {
      toast.error('Utilisateur non connecté');
      return;
    }

    try {
      setAcceptingId(deliveryId);
      await livraisonsAPI.accept(deliveryId, user.id);
      toast.success('Livraison acceptée!');
      navigate('/livreur/active');
    } catch (error) {
      console.error('Error accepting delivery:', error);
      toast.error('Erreur lors de l\'acceptation');
    } finally {
      setAcceptingId(null);
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center py-20">
        <Loader2 className="h-12 w-12 animate-spin text-orange-600" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Livraisons disponibles</h1>
          <p className="text-gray-600 mt-2">{deliveries.length} livraison{deliveries.length !== 1 ? 's' : ''} disponible{deliveries.length !== 1 ? 's' : ''}</p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={fetchAvailableDeliveries}
          disabled={loading}
        >
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Actualiser'}
        </Button>
      </div>

      {/* Deliveries */}
      {deliveries.length === 0 ? (
        <Card>
          <CardContent className="py-20 text-center">
            <Package className="h-16 w-16 mx-auto text-gray-300 mb-4" />
            <p className="text-gray-500 text-lg">Aucune livraison disponible</p>
            <p className="text-sm text-gray-400 mt-2">Revenez plus tard pour de nouvelles livraisons</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {deliveries.map((delivery) => (
            <Card key={delivery.id} className="hover:shadow-lg transition-shadow">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle className="text-lg">Livraison #{delivery.id.slice(0, 8)}</CardTitle>
                    <CardDescription>
                      {new Date(delivery.created_at).toLocaleTimeString('fr-FR', {
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </CardDescription>
                  </div>
                  <Badge className="bg-yellow-100 text-yellow-800">Nouvelle</Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Order Details */}
                {delivery.order && (
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm font-medium text-gray-700 mb-2">Commande:</p>
                    <div className="space-y-1">
                      {delivery.order.items.slice(0, 3).map((item, index) => (
                        <p key={index} className="text-sm text-gray-600">
                          {item.quantity}x {item.plat_name}
                        </p>
                      ))}
                      {delivery.order.items.length > 3 && (
                        <p className="text-xs text-gray-500">+{delivery.order.items.length - 3} autre(s)</p>
                      )}
                    </div>
                    <p className="text-sm font-bold text-orange-600 mt-2">
                      Total: {delivery.order.total_price.toFixed(2)} €
                    </p>
                  </div>
                )}

                {/* Addresses */}
                <div className="space-y-3">
                  <div className="flex items-start space-x-2">
                    <MapPin className="h-5 w-5 text-green-600 mt-0.5 flex-shrink-0" />
                    <div className="flex-1">
                      <p className="text-xs text-gray-500">Récupération</p>
                      <p className="text-sm font-medium">{delivery.pickup_address}</p>
                    </div>
                  </div>
                  <div className="flex items-start space-x-2">
                    <MapPin className="h-5 w-5 text-orange-600 mt-0.5 flex-shrink-0" />
                    <div className="flex-1">
                      <p className="text-xs text-gray-500">Livraison</p>
                      <p className="text-sm font-medium">{delivery.delivery_address}</p>
                    </div>
                  </div>
                </div>

                {/* Stats */}
                {(delivery.distance_km || delivery.estimated_time_minutes) && (
                  <div className="flex items-center space-x-4 pt-3 border-t">
                    {delivery.distance_km && (
                      <div className="flex items-center space-x-1">
                        <MapPin className="h-4 w-4 text-gray-400" />
                        <span className="text-sm font-medium">{delivery.distance_km.toFixed(1)} km</span>
                      </div>
                    )}
                    {delivery.estimated_time_minutes && (
                      <div className="flex items-center space-x-1">
                        <Clock className="h-4 w-4 text-gray-400" />
                        <span className="text-sm font-medium">{delivery.estimated_time_minutes} min</span>
                      </div>
                    )}
                  </div>
                )}

                {/* Accept Button */}
                <Button
                  onClick={() => handleAccept(delivery.id)}
                  disabled={acceptingId === delivery.id}
                  className="w-full bg-orange-600 hover:bg-orange-700"
                  size="lg"
                >
                  {acceptingId === delivery.id ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Acceptation...
                    </>
                  ) : (
                    'Accepter la livraison'
                  )}
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};

export default AvailableDeliveries;

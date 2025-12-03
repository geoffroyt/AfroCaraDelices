import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { restaurantsAPI, commandesAPI } from '@/services/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Loader2 } from 'lucide-react';
import { toast } from 'sonner';

const OrdersManagement = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [restaurant, setRestaurant] = useState(null);
  const [orders, setOrders] = useState([]);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchData();
  }, [filter]);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      // Get restaurant
      const restaurantsRes = await restaurantsAPI.getAll();
      const myRestaurant = restaurantsRes.data.find(r => r.owner_id === user?.id);
      
      if (myRestaurant) {
        setRestaurant(myRestaurant);
        
        // Get orders
        const params = { restaurant_id: myRestaurant.id };
        if (filter !== 'all') {
          params.status = filter;
        }
        const ordersRes = await commandesAPI.getAll(params);
        setOrders(ordersRes.data);
      }
    } catch (error) {
      console.error('Error fetching data:', error);
      toast.error('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (orderId, newStatus) => {
    try {
      await commandesAPI.updateStatus(orderId, newStatus);
      toast.success('Statut mis à jour');
      fetchData();
    } catch (error) {
      console.error('Error updating status:', error);
      toast.error('Erreur lors de la mise à jour');
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      en_attente: 'bg-yellow-100 text-yellow-800',
      confirmee: 'bg-blue-100 text-blue-800',
      en_preparation: 'bg-purple-100 text-purple-800',
      prete: 'bg-green-100 text-green-800',
      en_livraison: 'bg-orange-100 text-orange-800',
      livree: 'bg-green-100 text-green-800',
      annulee: 'bg-red-100 text-red-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusLabel = (status) => {
    const labels = {
      en_attente: 'En attente',
      confirmee: 'Confirmée',
      en_preparation: 'En préparation',
      prete: 'Prête',
      en_livraison: 'En livraison',
      livree: 'Livrée',
      annulee: 'Annulée',
    };
    return labels[status] || status;
  };

  const getNextStatus = (currentStatus) => {
    const workflow = {
      en_attente: 'confirmee',
      confirmee: 'en_preparation',
      en_preparation: 'prete',
      prete: 'en_livraison',
    };
    return workflow[currentStatus];
  };

  const getNextStatusLabel = (currentStatus) => {
    const nextStatus = getNextStatus(currentStatus);
    return nextStatus ? getStatusLabel(nextStatus) : null;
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

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Gestion des Commandes</h1>
          <p className="text-gray-600 mt-2">{restaurant.name}</p>
        </div>
        <Select value={filter} onValueChange={setFilter}>
          <SelectTrigger className="w-48">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Toutes</SelectItem>
            <SelectItem value="en_attente">En attente</SelectItem>
            <SelectItem value="confirmee">Confirmées</SelectItem>
            <SelectItem value="en_preparation">En préparation</SelectItem>
            <SelectItem value="prete">Prêtes</SelectItem>
            <SelectItem value="en_livraison">En livraison</SelectItem>
            <SelectItem value="livree">Livrées</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Orders */}
      {orders.length === 0 ? (
        <Card>
          <CardContent className="py-20 text-center">
            <p className="text-gray-500 text-lg">Aucune commande</p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => (
            <Card key={order.id}>
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle>Commande #{order.id.slice(0, 8)}</CardTitle>
                    <CardDescription>
                      {new Date(order.created_at).toLocaleDateString('fr-FR', {
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </CardDescription>
                  </div>
                  <Badge className={getStatusColor(order.status)}>
                    {getStatusLabel(order.status)}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Items */}
                  <div>
                    <h4 className="font-medium text-sm text-gray-700 mb-2">Articles:</h4>
                    <div className="space-y-1">
                      {order.items.map((item, index) => (
                        <div key={index} className="flex justify-between text-sm">
                          <span>{item.quantity}x {item.plat_name}</span>
                          <span className="font-medium">{item.subtotal.toFixed(2)} €</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Delivery */}
                  <div className="text-sm">
                    <span className="text-gray-600">Livraison:</span>{' '}
                    <span className="font-medium">{order.delivery_address}</span>
                  </div>

                  {order.notes && (
                    <div className="text-sm">
                      <span className="text-gray-600">Instructions:</span>{' '}
                      <span>{order.notes}</span>
                    </div>
                  )}

                  {/* Total */}
                  <div className="flex justify-between pt-3 border-t font-semibold">
                    <span>Total:</span>
                    <span className="text-orange-600">{order.total_price.toFixed(2)} €</span>
                  </div>

                  {/* Actions */}
                  {getNextStatus(order.status) && (
                    <div className="pt-3 border-t">
                      <Button
                        onClick={() => handleStatusChange(order.id, getNextStatus(order.status))}
                        className="w-full bg-orange-600 hover:bg-orange-700"
                      >
                        Passer à: {getNextStatusLabel(order.status)}
                      </Button>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};

export default OrdersManagement;

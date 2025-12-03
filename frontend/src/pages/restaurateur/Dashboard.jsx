import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { restaurantsAPI, commandesAPI, analyticsAPI } from '@/services/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { DollarSign, ShoppingBag, TrendingUp, Star, Loader2 } from 'lucide-react';
import { toast } from 'sonner';

const Dashboard = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [restaurant, setRestaurant] = useState(null);
  const [recentOrders, setRecentOrders] = useState([]);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Get restaurant owned by user
      const restaurantsRes = await restaurantsAPI.getAll();
      const myRestaurant = restaurantsRes.data.find(r => r.owner_id === user?.id);
      
      if (myRestaurant) {
        setRestaurant(myRestaurant);
        
        // Get recent orders
        const ordersRes = await commandesAPI.getAll({ restaurant_id: myRestaurant.id, limit: 5 });
        setRecentOrders(ordersRes.data);
        
        // Get analytics
        const analyticsRes = await analyticsAPI.getRestaurantAnalytics(myRestaurant.id, 7);
        setAnalytics(analyticsRes.data);
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Erreur lors du chargement des données');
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
        <p className="text-gray-500 text-lg">Aucun restaurant trouvé</p>
        <p className="text-sm text-gray-400 mt-2">Contactez l'administrateur pour créer votre restaurant</p>
      </div>
    );
  }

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

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Bienvenue, {user?.name}</p>
      </div>

      {/* Restaurant Info */}
      <Card>
        <CardHeader>
          <CardTitle>{restaurant.name}</CardTitle>
          <CardDescription>{restaurant.description}</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="flex items-center space-x-2">
              <Star className="h-5 w-5 fill-yellow-400 text-yellow-400" />
              <div>
                <p className="text-2xl font-bold">{restaurant.rating.toFixed(1)}</p>
                <p className="text-xs text-gray-500">{restaurant.total_reviews} avis</p>
              </div>
            </div>
            <div>
              <p className="text-2xl font-bold">{restaurant.delivery_time} min</p>
              <p className="text-xs text-gray-500">Temps de livraison</p>
            </div>
            <div>
              <p className="text-2xl font-bold">{restaurant.delivery_fee.toFixed(2)} €</p>
              <p className="text-xs text-gray-500">Frais de livraison</p>
            </div>
            <div>
              <Badge className={restaurant.is_open ? 'bg-green-600' : 'bg-red-600'}>
                {restaurant.is_open ? 'Ouvert' : 'Fermé'}
              </Badge>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Stats */}
      {analytics && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Revenu (7j)</CardTitle>
              <DollarSign className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.total_revenue.toFixed(2)} €</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Commandes (7j)</CardTitle>
              <ShoppingBag className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.total_orders}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Panier moyen</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.avg_order_value.toFixed(2)} €</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Taux réussite</CardTitle>
              <Star className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {analytics.summary.total_orders > 0
                  ? Math.round((analytics.summary.orders_by_status.livree / analytics.summary.total_orders) * 100)
                  : 0}%
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Recent Orders */}
      <Card>
        <CardHeader>
          <CardTitle>Commandes récentes</CardTitle>
          <CardDescription>Dernières commandes reçues</CardDescription>
        </CardHeader>
        <CardContent>
          {recentOrders.length === 0 ? (
            <p className="text-gray-500 text-center py-8">Aucune commande</p>
          ) : (
            <div className="space-y-4">
              {recentOrders.map((order) => (
                <div key={order.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex-1">
                    <p className="font-medium">Commande #{order.id.slice(0, 8)}</p>
                    <p className="text-sm text-gray-600">
                      {order.items.length} article{order.items.length > 1 ? 's' : ''}
                    </p>
                  </div>
                  <div className="flex items-center space-x-4">
                    <p className="font-bold text-orange-600">{order.total_price.toFixed(2)} €</p>
                    <Badge className={getStatusColor(order.status)}>
                      {getStatusLabel(order.status)}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default Dashboard;

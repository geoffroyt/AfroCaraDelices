import React, { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { livraisonsAPI, analyticsAPI } from '@/services/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { TruckIcon, Package, CheckCircle, TrendingUp, Loader2 } from 'lucide-react';
import { toast } from 'sonner';

const Dashboard = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [deliveries, setDeliveries] = useState([]);
  const [activeDelivery, setActiveDelivery] = useState(null);
  const [analytics, setAnalytics] = useState(null);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Get deliveries for this livreur
      const deliveriesRes = await livraisonsAPI.getAll({ livreur_id: user?.id, limit: 5 });
      setDeliveries(deliveriesRes.data);
      
      // Find active delivery
      const active = deliveriesRes.data.find(
        d => d.status === 'acceptee' || d.status === 'en_cours'
      );
      setActiveDelivery(active);
      
      // Get analytics
      const analyticsRes = await analyticsAPI.getLivreurAnalytics(user?.id, 7);
      setAnalytics(analyticsRes.data);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      toast.error('Erreur lors du chargement des données');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      en_attente: 'bg-yellow-100 text-yellow-800',
      acceptee: 'bg-blue-100 text-blue-800',
      en_cours: 'bg-purple-100 text-purple-800',
      livree: 'bg-green-100 text-green-800',
      annulee: 'bg-red-100 text-red-800',
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusLabel = (status) => {
    const labels = {
      en_attente: 'En attente',
      acceptee: 'Acceptée',
      en_cours: 'En cours',
      livree: 'Livrée',
      annulee: 'Annulée',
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

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Bienvenue, {user?.name}</p>
      </div>

      {/* Stats */}
      {analytics && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Livraisons (7j)</CardTitle>
              <Package className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.total_deliveries}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Complétées</CardTitle>
              <CheckCircle className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.completed_deliveries}</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Distance totale</CardTitle>
              <TruckIcon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.total_distance_km.toFixed(1)} km</div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Temps moyen</CardTitle>
              <TrendingUp className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{analytics.summary.avg_delivery_time_minutes.toFixed(0)} min</div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Active Delivery */}
      {activeDelivery && (
        <Card className="border-orange-200 bg-orange-50">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>Livraison en cours</CardTitle>
              <Badge className={getStatusColor(activeDelivery.status)}>
                {getStatusLabel(activeDelivery.status)}
              </Badge>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-600">Point de départ:</p>
                <p className="font-medium">{activeDelivery.pickup_address}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Destination:</p>
                <p className="font-medium">{activeDelivery.delivery_address}</p>
              </div>
              {activeDelivery.distance_km && (
                <div className="flex items-center space-x-4">
                  <div>
                    <p className="text-sm text-gray-600">Distance</p>
                    <p className="font-bold">{activeDelivery.distance_km.toFixed(1)} km</p>
                  </div>
                  {activeDelivery.estimated_time_minutes && (
                    <div>
                      <p className="text-sm text-gray-600">Temps estimé</p>
                      <p className="font-bold">{activeDelivery.estimated_time_minutes} min</p>
                    </div>
                  )}
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Recent Deliveries */}
      <Card>
        <CardHeader>
          <CardTitle>Livraisons récentes</CardTitle>
          <CardDescription>Vos dernières livraisons</CardDescription>
        </CardHeader>
        <CardContent>
          {deliveries.length === 0 ? (
            <p className="text-gray-500 text-center py-8">Aucune livraison</p>
          ) : (
            <div className="space-y-4">
              {deliveries.map((delivery) => (
                <div key={delivery.id} className="flex items-center justify-between p-4 border rounded-lg">
                  <div className="flex-1">
                    <p className="font-medium">Livraison #{delivery.id.slice(0, 8)}</p>
                    <p className="text-sm text-gray-600">{delivery.delivery_address}</p>
                  </div>
                  <div className="flex items-center space-x-4">
                    {delivery.distance_km && (
                      <p className="text-sm font-medium">{delivery.distance_km.toFixed(1)} km</p>
                    )}
                    <Badge className={getStatusColor(delivery.status)}>
                      {getStatusLabel(delivery.status)}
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

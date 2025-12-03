import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, CheckCircle, XCircle, FileText, User, Mail, Phone, MapPin, Calendar } from 'lucide-react';
import { toast } from 'sonner';
import axios from 'axios';

const apiClient = axios.create({
  baseURL: `${import.meta.env.VITE_BACKEND_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token interceptor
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

const Validations = () => {
  const [pendingUsers, setPendingUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [processing, setProcessing] = useState(null);

  useEffect(() => {
    fetchPendingUsers();
  }, []);

  const fetchPendingUsers = async () => {
    try {
      setLoading(true);
      const response = await apiClient.get('/admin/users/pending');
      setPendingUsers(response.data);
    } catch (error) {
      console.error('Error fetching pending users:', error);
      toast.error('Erreur lors du chargement');
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (userId) => {
    if (!window.confirm('Approuver cet utilisateur?')) {
      return;
    }

    try {
      setProcessing(userId);
      await apiClient.patch(`/admin/users/${userId}/verify`, {});
      toast.success('Utilisateur approuvé avec succès');
      fetchPendingUsers();
    } catch (error) {
      console.error('Error approving user:', error);
      toast.error('Erreur lors de l\'approbation');
    } finally {
      setProcessing(null);
    }
  };

  const handleReject = async (userId) => {
    const reason = window.prompt('Raison du rejet (optionnel):');
    
    if (reason === null) {
      // User cancelled
      return;
    }

    try {
      setProcessing(userId);
      
      // Use new reject endpoint that sends email
      await apiClient.patch(`/admin/users/${userId}/reject`, { 
        reason: reason || "Informations incomplètes ou ne répondant pas aux critères requis."
      });
      
      toast.success('Utilisateur rejeté et email envoyé');
      fetchPendingUsers();
    } catch (error) {
      console.error('Error rejecting user:', error);
      toast.error('Erreur lors du rejet');
    } finally {
      setProcessing(null);
    }
  };

  const getRoleBadgeColor = (role) => {
    const colors = {
      restaurateur: 'bg-purple-100 text-purple-800',
      livreur: 'bg-green-100 text-green-800',
    };
    return colors[role] || 'bg-gray-100 text-gray-800';
  };

  const getRoleLabel = (role) => {
    const labels = {
      restaurateur: 'Restaurateur',
      livreur: 'Livreur',
    };
    return labels[role] || role;
  };

  const getRequiredDocuments = (role) => {
    if (role === 'restaurateur') {
      return [
        { key: 'license', label: '📋 Licence restaurant / Permis d\'exploitation' },
        { key: 'id_card', label: '🆔 Carte d\'identité recto-verso' },
        { key: 'commerce_register', label: '🏢 Registre du commerce', optional: true },
      ];
    } else if (role === 'livreur') {
      return [
        { key: 'driver_license', label: '🚗 Permis de conduire' },
        { key: 'id_card', label: '🆔 Carte d\'identité' },
        { key: 'insurance', label: '🛡️ Assurance responsabilité civile' },
      ];
    }
    return [];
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
        <h1 className="text-3xl font-bold text-gray-900">Validations en attente</h1>
        <p className="text-gray-600 mt-2">
          {pendingUsers.length} demande{pendingUsers.length !== 1 ? 's' : ''} en attente de validation
        </p>
      </div>

      {/* Info Alert */}
      <Alert className="bg-blue-50 border-blue-200">
        <FileText className="h-4 w-4 text-blue-600" />
        <AlertDescription className="text-blue-800">
          Vérifiez les documents fournis avant d'approuver les nouveaux restaurateurs et livreurs
        </AlertDescription>
      </Alert>

      {/* Pending Users List */}
      {pendingUsers.length === 0 ? (
        <Card>
          <CardContent className="py-20 text-center">
            <CheckCircle className="h-16 w-16 text-green-500 mx-auto mb-4" />
            <p className="text-gray-500 text-lg">Aucune demande en attente</p>
            <p className="text-gray-400 text-sm mt-2">Toutes les validations ont été traitées</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-6">
          {pendingUsers.map((user) => (
            <Card key={user.id} className="border-l-4 border-l-orange-500">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div>
                    <CardTitle className="flex items-center gap-3">
                      <User className="h-5 w-5 text-gray-500" />
                      {user.name}
                      <Badge className={getRoleBadgeColor(user.role)}>
                        {getRoleLabel(user.role)}
                      </Badge>
                    </CardTitle>
                    <p className="text-sm text-gray-500 mt-1">
                      Demande reçue le {new Date(user.created_at).toLocaleDateString('fr-FR', {
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit',
                      })}
                    </p>
                  </div>
                </div>
              </CardHeader>

              <CardContent className="space-y-6">
                {/* User Information */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-3">
                    <div className="flex items-start space-x-3">
                      <Mail className="h-5 w-5 text-gray-400 mt-0.5" />
                      <div>
                        <p className="text-sm text-gray-500">Email</p>
                        <p className="font-medium">{user.email}</p>
                      </div>
                    </div>

                    <div className="flex items-start space-x-3">
                      <Phone className="h-5 w-5 text-gray-400 mt-0.5" />
                      <div>
                        <p className="text-sm text-gray-500">Téléphone</p>
                        <p className="font-medium">{user.phone}</p>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-3">
                    {user.address && (
                      <div className="flex items-start space-x-3">
                        <MapPin className="h-5 w-5 text-gray-400 mt-0.5" />
                        <div>
                          <p className="text-sm text-gray-500">Adresse</p>
                          <p className="font-medium">{user.address}</p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Required Documents Section */}
                <div className="pt-4 border-t">
                  <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
                    <FileText className="h-5 w-5 mr-2 text-blue-600" />
                    Documents requis
                  </h3>

                  <div className="space-y-2">
                    {getRequiredDocuments(user.role).map((doc) => {
                      const hasDoc = user.documents && user.documents[doc.key];
                      return (
                        <div
                          key={doc.key}
                          className={`flex items-center justify-between p-3 rounded-lg ${
                            hasDoc ? 'bg-green-50 border border-green-200' : 'bg-gray-50 border border-gray-200'
                          }`}
                        >
                          <div className="flex items-center space-x-3">
                            <span className="text-sm">{doc.label}</span>
                            {doc.optional && (
                              <Badge variant="outline" className="text-xs">Optionnel</Badge>
                            )}
                          </div>
                          {hasDoc ? (
                            <div className="flex items-center space-x-2">
                              <CheckCircle className="h-5 w-5 text-green-600" />
                              <Button
                                variant="outline"
                                size="sm"
                                onClick={() => window.open(user.documents[doc.key], '_blank')}
                              >
                                Voir
                              </Button>
                            </div>
                          ) : (
                            <span className="text-sm text-gray-500">
                              {doc.optional ? 'Non fourni' : '❌ Manquant'}
                            </span>
                          )}
                        </div>
                      );
                    })}

                    {/* Note if no documents uploaded */}
                    {(!user.documents || Object.keys(user.documents).length === 0) && (
                      <Alert variant="destructive" className="mt-3">
                        <AlertDescription>
                          ⚠️ Aucun document n'a été téléchargé lors de l'inscription. 
                          Veuillez contacter l'utilisateur pour obtenir les documents requis.
                        </AlertDescription>
                      </Alert>
                    )}
                  </div>
                </div>

                {/* Action Buttons */}
                <div className="flex items-center space-x-3 pt-4 border-t">
                  <Button
                    onClick={() => handleApprove(user.id)}
                    disabled={processing === user.id}
                    className="bg-green-600 hover:bg-green-700"
                  >
                    {processing === user.id ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Traitement...
                      </>
                    ) : (
                      <>
                        <CheckCircle className="h-4 w-4 mr-2" />
                        Approuver
                      </>
                    )}
                  </Button>

                  <Button
                    variant="outline"
                    onClick={() => handleReject(user.id)}
                    disabled={processing === user.id}
                    className="border-red-300 text-red-600 hover:bg-red-50"
                  >
                    <XCircle className="h-4 w-4 mr-2" />
                    Rejeter
                  </Button>

                  <div className="flex-1 text-right text-sm text-gray-500">
                    ID: {user.id.substring(0, 8)}...
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};

export default Validations;

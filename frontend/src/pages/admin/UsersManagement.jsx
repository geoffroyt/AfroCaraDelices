import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Input } from '@/components/ui/input';
import { Loader2, Search, Edit, Trash2 } from 'lucide-react';
import { toast } from 'sonner';
import axios from 'axios';

const UsersManagement = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [roleFilter, setRoleFilter] = useState('all');

  useEffect(() => {
    fetchUsers();
  }, [roleFilter]);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('access_token');
      const params = roleFilter !== 'all' ? { role: roleFilter } : {};
      
      console.log('Fetching users from:', `${import.meta.env.VITE_BACKEND_URL}/api/admin/users`);
      
      const response = await axios.get(
        `${import.meta.env.VITE_BACKEND_URL}/api/admin/users`,
        { 
          headers: { Authorization: `Bearer ${token}` },
          params
        }
      );
      
      console.log('API Response:', response.data); // Debug log
      
      // Gestion de différentes structures de réponse
      let usersData = [];
      
      if (Array.isArray(response.data)) {
        // Si la réponse est directement un tableau
        usersData = response.data;
      } else if (response.data && Array.isArray(response.data.users)) {
        // Si la réponse a une propriété "users"
        usersData = response.data.users;
      } else if (response.data && Array.isArray(response.data.data)) {
        // Si la réponse a une propriété "data"
        usersData = response.data.data;
      } else if (response.data && typeof response.data === 'object') {
        // Si c'est un objet, convertir en tableau
        usersData = Object.values(response.data);
      }
      
      console.log('Processed users data:', usersData); // Debug log
      setUsers(usersData);
      
    } catch (error) {
      console.error('Error fetching users:', error);
      console.error('Error response:', error.response); // Debug log
      toast.error('Erreur lors du chargement des utilisateurs');
      setUsers([]);
    } finally {
      setLoading(false);
    }
  };

  const handleRoleChange = async (userId, newRole) => {
    if (!window.confirm(`Changer le rôle de cet utilisateur en ${newRole}?`)) {
      return;
    }

    try {
      const token = localStorage.getItem('access_token');
      await axios.patch(
        `${import.meta.env.VITE_BACKEND_URL}/api/admin/users/${userId}/role`,
        { role: newRole },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success('Rôle mis à jour');
      fetchUsers();
    } catch (error) {
      console.error('Error updating role:', error);
      toast.error('Erreur lors de la mise à jour');
    }
  };

  const handleToggleStatus = async (userId, currentStatus) => {
    try {
      const token = localStorage.getItem('access_token');
      await axios.patch(
        `${import.meta.env.VITE_BACKEND_URL}/api/admin/users/${userId}/status`,
        { is_active: !currentStatus },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      toast.success(`Utilisateur ${!currentStatus ? 'activé' : 'désactivé'}`);
      fetchUsers();
    } catch (error) {
      console.error('Error toggling status:', error);
      toast.error('Erreur lors de la mise à jour');
    }
  };

  const getRoleBadgeColor = (role) => {
    const colors = {
      client: 'bg-blue-100 text-blue-800',
      restaurateur: 'bg-purple-100 text-purple-800',
      livreur: 'bg-green-100 text-green-800',
      admin: 'bg-red-100 text-red-800',
    };
    return colors[role] || 'bg-gray-100 text-gray-800';
  };

  const getRoleLabel = (role) => {
    const labels = {
      client: 'Client',
      restaurateur: 'Restaurateur',
      livreur: 'Livreur',
      admin: 'Admin',
    };
    return labels[role] || role;
  };

  // S'assurer que filteredUsers est toujours un tableau
  const filteredUsers = Array.isArray(users) 
    ? users.filter(user =>
        user && 
        (user.name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        user.email?.toLowerCase().includes(searchTerm.toLowerCase()))
      )
    : [];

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
        <h1 className="text-3xl font-bold text-gray-900">Gestion des utilisateurs</h1>
        <p className="text-gray-600 mt-2">{users.length} utilisateur{users.length !== 1 ? 's' : ''} au total</p>
      </div>

      {/* Filters */}
      <div className="flex gap-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
          <Input
            type="text"
            placeholder="Rechercher par nom ou email..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-10"
          />
        </div>
        <Select value={roleFilter} onValueChange={setRoleFilter}>
          <SelectTrigger className="w-48">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">Tous les rôles</SelectItem>
            <SelectItem value="client">Clients</SelectItem>
            <SelectItem value="restaurateur">Restaurateurs</SelectItem>
            <SelectItem value="livreur">Livreurs</SelectItem>
            <SelectItem value="admin">Admins</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Users Table */}
      {filteredUsers.length === 0 ? (
        <Card>
          <CardContent className="py-20 text-center">
            <p className="text-gray-500 text-lg">
              {Array.isArray(users) && users.length > 0 
                ? 'Aucun utilisateur ne correspond à votre recherche' 
                : 'Aucun utilisateur trouvé'
              }
            </p>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead className="bg-gray-50 border-b">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Utilisateur</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Email</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Rôle</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Statut</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200">
                  {filteredUsers.map((user) => (
                    <tr key={user.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4">
                        <div>
                          <div className="font-medium text-gray-900">{user.name || 'N/A'}</div>
                          <div className="text-sm text-gray-500">{user.phone || 'N/A'}</div>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-sm text-gray-900">{user.email || 'N/A'}</td>
                      <td className="px-6 py-4">
                        <Select
                          value={user.role}
                          onValueChange={(newRole) => handleRoleChange(user.id, newRole)}
                        >
                          <SelectTrigger className="w-36">
                            <Badge className={getRoleBadgeColor(user.role)}>
                              {getRoleLabel(user.role)}
                            </Badge>
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="client">Client</SelectItem>
                            <SelectItem value="restaurateur">Restaurateur</SelectItem>
                            <SelectItem value="livreur">Livreur</SelectItem>
                            <SelectItem value="admin">Admin</SelectItem>
                          </SelectContent>
                        </Select>
                      </td>
                      <td className="px-6 py-4">
                        <Button
                          variant={user.is_active ? 'default' : 'outline'}
                          size="sm"
                          onClick={() => handleToggleStatus(user.id, user.is_active)}
                          className={user.is_active ? 'bg-green-600 hover:bg-green-700' : ''}
                        >
                          {user.is_active ? 'Actif' : 'Inactif'}
                        </Button>
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex items-center space-x-2">
                          <Button variant="ghost" size="sm" disabled>
                            <Edit className="h-4 w-4" />
                          </Button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default UsersManagement;
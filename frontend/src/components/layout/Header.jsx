import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { ShoppingCart, User, LogOut, Home } from 'lucide-react';
import CartWidget from '@/components/cart/CartWidget';

const Header = () => {
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <header className="bg-white shadow-sm border-b sticky top-0 z-50" data-testid="main-header">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2" data-testid="logo-link">
            <div className="text-2xl font-bold text-orange-600">🍲</div>
            <span className="text-xl font-bold text-gray-900">Délices Afro-Caraïbe</span>
          </Link>

          {/* Navigation */}
          <nav className="hidden md:flex items-center space-x-6">
            {isAuthenticated && (
              <>
                <Link
                  to="/client/explorer"
                  className="text-gray-700 hover:text-orange-600 font-medium transition"
                  data-testid="explorer-link"
                >
                  Explorer
                </Link>
                <Link
                  to="/client/orders"
                  className="text-gray-700 hover:text-orange-600 font-medium transition"
                  data-testid="orders-link"
                >
                  Mes Commandes
                </Link>
              </>
            )}
          </nav>

          {/* Right side */}
          <div className="flex items-center space-x-4">
            {isAuthenticated ? (
              <>
                <CartWidget />
                <div className="flex items-center space-x-2">
                  <Link to="/client/profile" data-testid="profile-link">
                    <Button variant="ghost" size="sm" className="flex items-center space-x-2">
                      <User className="h-5 w-5" />
                      <span className="hidden md:inline">{user?.name}</span>
                    </Button>
                  </Link>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={handleLogout}
                    className="flex items-center space-x-2"
                    data-testid="logout-button"
                  >
                    <LogOut className="h-5 w-5" />
                    <span className="hidden md:inline">Déconnexion</span>
                  </Button>
                </div>
              </>
            ) : (
              <Link to="/login" data-testid="login-link">
                <Button className="bg-orange-600 hover:bg-orange-700">
                  Connexion
                </Button>
              </Link>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;

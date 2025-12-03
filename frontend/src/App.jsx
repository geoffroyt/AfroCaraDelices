import React, { lazy, Suspense } from "react";
import "@/App.css";
import { Outlet } from "react-router-dom";
import { Toaster } from "sonner";

// Contexts globaux
import { AuthProvider } from "@/contexts/AuthContext";
import { CartProvider } from "@/contexts/CartContext";

// Composant de chargement
const LoadingSpinner = () => (
  <div className="min-h-screen flex items-center justify-center">
    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-600"></div>
  </div>
);

export default function App() {
  return (
    <AuthProvider>
      <CartProvider>
        <div className="min-h-screen">
          <Suspense fallback={<LoadingSpinner />}>
            <Outlet />
          </Suspense>
        </div>
        <Toaster position="top-right" richColors />
      </CartProvider>
    </AuthProvider>
  );
}
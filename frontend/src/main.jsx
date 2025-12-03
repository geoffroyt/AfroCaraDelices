import React from "react";
import ReactDOM from "react-dom/client";
import "@/index.css";
import { RouterProvider, createBrowserRouter, Navigate } from "react-router-dom";
import App from "@/App";

// pages publiques
import Home from "@/pages/Home";
import Login from "@/pages/Login";
import TestAPI from "@/pages/TestAPI";

// client
import ClientLayout from "@/pages/client/ClientLayout";
import Explorer from "@/pages/client/Explorer";
import RestaurantDetail from "@/pages/client/RestaurantDetail";
import Checkout from "@/pages/client/Checkout";
import Orders from "@/pages/client/Orders";
import Profile from "@/pages/client/Profile";

// restaurateur
import RestaurateurLayout from "@/pages/restaurateur/RestaurateurLayout";
import RestaurateurDashboard from "@/pages/restaurateur/Dashboard";
import MenuManagement from "@/pages/restaurateur/MenuManagement";
import AddPlat from "@/pages/restaurateur/AddPlat";
import CategoriesManagement from "@/pages/restaurateur/CategoriesManagement";
import OrdersManagement from "@/pages/restaurateur/OrdersManagement";
import RestaurateurAnalytics from "@/pages/restaurateur/Analytics";

// livreur
import LivreurLayout from "@/pages/livreur/LivreurLayout";
import LivreurDashboard from "@/pages/livreur/Dashboard";
import AvailableDeliveries from "@/pages/livreur/AvailableDeliveries";
import ActiveDelivery from "@/pages/livreur/ActiveDelivery";
import LivreurHistory from "@/pages/livreur/History";

// admin
import AdminLayout from "@/pages/admin/AdminLayout";
import AdminDashboard from "@/pages/admin/Dashboard";
import UsersManagement from "@/pages/admin/UsersManagement";
import AdminSettings from "@/pages/admin/Settings";
import Validations from "@/pages/admin/Validations";

/* ===========================
   ProtectedRoute INLINE (Option B)
   =========================== */
function ProtectedRoute({ children, allowedRoles = [] }) {
  const token = localStorage.getItem("access_token");
  const storedUser = localStorage.getItem("user");

  // Non connecté -> login
  if (!token) return <Navigate to="/login" replace />;

  // Si des rôles sont requis
  if (allowedRoles.length > 0 && storedUser) {
    let userData = null;
    try {
      userData = JSON.parse(storedUser);
    } catch {
      return <Navigate to="/login" replace />;
    }

    const role = (userData?.role || "").toLowerCase();
    const ok = allowedRoles.map((r) => r.toLowerCase()).includes(role);

    if (!ok) {
      const redirectPath =
        role === "restaurateur" ? "/restaurateur/dashboard" :
        role === "livreur"      ? "/livreur/dashboard"      :
        role === "admin"        ? "/admin/dashboard"        :
                                  "/client/explorer";
      return <Navigate to={redirectPath} replace />;
    }
  }

  return children;
}

/* ===========================
   Router (Data Router + future flags)
   =========================== */
const router = createBrowserRouter(
  [
    {
      path: "/",
      element: <App />, // Layout global (providers + <Outlet/>)
      children: [
        // Public
        { index: true, element: <Home /> },
        { path: "login", element: <Login /> },
        { path: "test-api", element: <TestAPI /> },

        // Client (protégé)
        {
          path: "client",
          element: (
            <ProtectedRoute allowedRoles={["client", "admin"]}>
              <ClientLayout />
            </ProtectedRoute>
          ),
          children: [
            { index: true, element: <Navigate to="/client/explorer" replace /> },
            { path: "explorer", element: <Explorer /> },
            { path: "restaurants/:id", element: <RestaurantDetail /> },
            { path: "checkout", element: <Checkout /> },
            { path: "orders", element: <Orders /> },
            { path: "profile", element: <Profile /> },
          ],
        },

        // Restaurateur (protégé)
        {
          path: "restaurateur",
          element: (
            <ProtectedRoute allowedRoles={["restaurateur", "admin"]}>
              <RestaurateurLayout />
            </ProtectedRoute>
          ),
          children: [
            { index: true, element: <Navigate to="/restaurateur/dashboard" replace /> },
            { path: "dashboard", element: <RestaurateurDashboard /> },
            { path: "menu", element: <MenuManagement /> },
            { path: "menu/add", element: <AddPlat /> },
            { path: "categories", element: <CategoriesManagement /> },
            { path: "orders", element: <OrdersManagement /> },
            { path: "analytics", element: <RestaurateurAnalytics /> },
          ],
        },

        // Livreur (protégé)
        {
          path: "livreur",
          element: (
            <ProtectedRoute allowedRoles={["livreur", "admin"]}>
              <LivreurLayout />
            </ProtectedRoute>
          ),
          children: [
            { index: true, element: <Navigate to="/livreur/dashboard" replace /> },
            { path: "dashboard", element: <LivreurDashboard /> },
            { path: "available", element: <AvailableDeliveries /> },
            { path: "active", element: <ActiveDelivery /> },
            { path: "history", element: <LivreurHistory /> },
          ],
        },

        // Admin (protégé)
        {
          path: "admin",
          element: (
            <ProtectedRoute allowedRoles={["admin"]}>
              <AdminLayout />
            </ProtectedRoute>
          ),
          children: [
            { index: true, element: <Navigate to="/admin/dashboard" replace /> },
            { path: "dashboard", element: <AdminDashboard /> },
            { path: "users", element: <UsersManagement /> },
            { path: "validations", element: <Validations /> },
            { path: "settings", element: <AdminSettings /> },
          ],
        },

        // Catch-all
        { path: "*", element: <Navigate to="/" replace /> },
      ],
    },
  ],
  {
    future: {
      v7_startTransition: true,
      v7_relativeSplatPath: true,
    },
  }
);

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <RouterProvider
      router={router}
      future={{
        v7_startTransition: true,
        v7_relativeSplatPath: true,
      }}
    />
  </React.StrictMode>
);

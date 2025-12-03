import React, { createContext, useContext, useState, useEffect } from 'react';

const CartContext = createContext(null);

export const useCart = () => {
  const context = useContext(CartContext);
  if (!context) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};

export const CartProvider = ({ children }) => {
  const [items, setItems] = useState([]);
  const [isOpen, setIsOpen] = useState(false);
  const [restaurantId, setRestaurantId] = useState(null);

  // Load cart from localStorage on mount
  useEffect(() => {
    const savedCart = localStorage.getItem('cart');
    if (savedCart) {
      const { items: savedItems, restaurantId: savedRestaurantId } = JSON.parse(savedCart);
      setItems(savedItems);
      setRestaurantId(savedRestaurantId);
    }
  }, []);

  // Save cart to localStorage whenever it changes
  useEffect(() => {
    localStorage.setItem('cart', JSON.stringify({ items, restaurantId }));
  }, [items, restaurantId]);

  const addItem = (plat, quantity = 1) => {
    // Check if adding from different restaurant
    if (restaurantId && restaurantId !== plat.restaurant_id) {
      const confirmClear = window.confirm(
        'Vous avez déjà des articles d\'un autre restaurant. Voulez-vous vider le panier?'
      );
      if (!confirmClear) return false;
      setItems([]);
    }

    setRestaurantId(plat.restaurant_id);

    setItems((prevItems) => {
      const existingItem = prevItems.find((item) => item.id === plat.id);

      if (existingItem) {
        return prevItems.map((item) =>
          item.id === plat.id
            ? { ...item, quantity: item.quantity + quantity }
            : item
        );
      }

      return [...prevItems, { ...plat, quantity }];
    });

    return true;
  };

  const removeItem = (platId) => {
    setItems((prevItems) => {
      const newItems = prevItems.filter((item) => item.id !== platId);
      if (newItems.length === 0) {
        setRestaurantId(null);
      }
      return newItems;
    });
  };

  const updateQuantity = (platId, quantity) => {
    if (quantity <= 0) {
      removeItem(platId);
      return;
    }

    setItems((prevItems) =>
      prevItems.map((item) =>
        item.id === platId ? { ...item, quantity } : item
      )
    );
  };

  const incrementQuantity = (platId) => {
    setItems((prevItems) =>
      prevItems.map((item) =>
        item.id === platId ? { ...item, quantity: item.quantity + 1 } : item
      )
    );
  };

  const decrementQuantity = (platId) => {
    setItems((prevItems) => {
      return prevItems.map((item) => {
        if (item.id === platId) {
          const newQuantity = item.quantity - 1;
          if (newQuantity <= 0) {
            return null;
          }
          return { ...item, quantity: newQuantity };
        }
        return item;
      }).filter(Boolean);
    });

    // Check if cart is empty after decrement
    const itemAfterDecrement = items.find(item => item.id === platId);
    if (itemAfterDecrement && itemAfterDecrement.quantity === 1) {
      const newItems = items.filter(item => item.id !== platId);
      if (newItems.length === 0) {
        setRestaurantId(null);
      }
    }
  };

  const clearCart = () => {
    setItems([]);
    setRestaurantId(null);
    localStorage.removeItem('cart');
  };

  const totalItems = items.reduce((sum, item) => sum + item.quantity, 0);
  const subtotal = items.reduce((sum, item) => sum + item.price * item.quantity, 0);

  const toggleCart = () => setIsOpen(!isOpen);
  const openCart = () => setIsOpen(true);
  const closeCart = () => setIsOpen(false);

  const value = {
    items,
    isOpen,
    restaurantId,
    addItem,
    removeItem,
    updateQuantity,
    incrementQuantity,
    decrementQuantity,
    clearCart,
    totalItems,
    subtotal,
    toggleCart,
    openCart,
    closeCart,
  };

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
};

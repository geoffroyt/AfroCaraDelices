import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '@/contexts/CartContext';
import { useAuth } from '@/contexts/AuthContext';
import { commandesAPI } from '@/services/api';
import { Elements } from '@stripe/react-stripe-js';
import { loadStripe } from '@stripe/stripe-js';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Separator } from '@/components/ui/separator';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { toast } from 'sonner';
import { ArrowLeft, Loader2, CreditCard, Wallet } from 'lucide-react';
import StripeCheckoutForm from '@/components/payments/StripeCheckoutForm';

// Initialize Stripe
const stripePromise = loadStripe(import.meta.env.VITE_STRIPE_PUBLISHABLE_KEY);

const Checkout = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { items, subtotal, restaurantId, clearCart } = useCart();
  const [loading, setLoading] = useState(false);
  const [deliveryAddress, setDeliveryAddress] = useState(user?.address || '');
  const [notes, setNotes] = useState('');
  const [paymentMethod, setPaymentMethod] = useState('card'); // 'card' or 'cash'
  const [clientSecret, setClientSecret] = useState(null);
  const [commandeId, setCommandeId] = useState(null);

  const deliveryFee = 2.50;
  const total = subtotal + deliveryFee;

  const handlePlaceOrder = async () => {
    if (!deliveryAddress) {
      toast.error('Veuillez entrer une adresse de livraison');
      return;
    }

    if (items.length === 0) {
      toast.error('Votre panier est vide');
      return;
    }

    setLoading(true);

    try {
      // Prepare order data
      const orderData = {
        restaurant_id: restaurantId,
        items: items.map(item => ({
          plat_id: item.id,
          plat_name: item.name,
          quantity: item.quantity,
          price: item.price,
          subtotal: item.price * item.quantity
        })),
        delivery_address: deliveryAddress,
        notes: notes || undefined
      };

      // Create order
      const response = await commandesAPI.create(orderData);
      const order = response.data;
      setCommandeId(order.id);

      if (paymentMethod === 'card') {
        // Create Stripe Payment Intent
        const paymentResponse = await fetch(
          `${import.meta.env.VITE_BACKEND_URL}/api/paiements/create-payment-intent?commande_id=${order.id}`,
          {
            method: 'POST',
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
              'Content-Type': 'application/json'
            }
          }
        );

        if (!paymentResponse.ok) {
          throw new Error('Failed to create payment intent');
        }

        const paymentData = await paymentResponse.json();
        setClientSecret(paymentData.client_secret);
      } else {
        // Cash on delivery - just complete the order
        toast.success('Commande passée avec succès!');
        clearCart();
        navigate(`/client/orders`);
      }
    } catch (error) {
      console.error('Error placing order:', error);
      toast.error(error.response?.data?.detail || 'Erreur lors de la commande');
    } finally {
      setLoading(false);
    }
  };

  const handlePaymentSuccess = () => {
    toast.success('Paiement réussi! Commande confirmée.');
    clearCart();
    navigate(`/client/orders`);
  };

  if (items.length === 0) {
    return (
      <div className="max-w-2xl mx-auto">
        <Card>
          <CardContent className="py-20 text-center">
            <p className="text-gray-500 text-lg mb-4">Votre panier est vide</p>
            <Button onClick={() => navigate('/client/explorer')}>
              Explorer les restaurants
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (clientSecret) {
    return (
      <div className="max-w-2xl mx-auto space-y-6">
        <Button
          variant="ghost"
          onClick={() => setClientSecret(null)}
          className="flex items-center space-x-2"
        >
          <ArrowLeft className="h-4 w-4" />
          <span>Retour</span>
        </Button>

        <h1 className="text-3xl font-bold">Paiement sécurisé</h1>

        <Elements stripe={stripePromise} options={{ clientSecret }}>
          <StripeCheckoutForm
            clientSecret={clientSecret}
            commandeId={commandeId}
            onSuccess={handlePaymentSuccess}
          />
        </Elements>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6" data-testid="checkout-page">
      <Button
        variant="ghost"
        onClick={() => navigate(-1)}
        className="flex items-center space-x-2"
        data-testid="back-button"
      >
        <ArrowLeft className="h-4 w-4" />
        <span>Retour</span>
      </Button>

      <h1 className="text-3xl font-bold">Finaliser la commande</h1>

      <div className="grid md:grid-cols-3 gap-6">
        <div className="md:col-span-2 space-y-6">
          {/* Delivery Info */}
          <Card>
            <CardHeader>
              <CardTitle>Informations de livraison</CardTitle>
              <CardDescription>Où souhaitez-vous être livré?</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="address">Adresse de livraison *</Label>
                <Input
                  id="address"
                  type="text"
                  placeholder="10 Rue de Rivoli, 75001 Paris"
                  value={deliveryAddress}
                  onChange={(e) => setDeliveryAddress(e.target.value)}
                  required
                  data-testid="delivery-address-input"
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="notes">Instructions de livraison (optionnel)</Label>
                <Input
                  id="notes"
                  type="text"
                  placeholder="Interphone, code, étage..."
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  data-testid="delivery-notes-input"
                />
              </div>
            </CardContent>
          </Card>

          {/* Payment Method */}
          <Card>
            <CardHeader>
              <CardTitle>Mode de paiement</CardTitle>
              <CardDescription>Choisissez votre mode de paiement</CardDescription>
            </CardHeader>
            <CardContent>
              <RadioGroup value={paymentMethod} onValueChange={setPaymentMethod}>
                <div className="flex items-center space-x-3 p-4 border rounded-lg cursor-pointer hover:bg-gray-50" onClick={() => setPaymentMethod('card')}>
                  <RadioGroupItem value="card" id="card" />
                  <CreditCard className="h-5 w-5 text-gray-600" />
                  <Label htmlFor="card" className="flex-1 cursor-pointer">
                    <div className="font-medium">Carte bancaire</div>
                    <div className="text-sm text-gray-600">Paiement sécurisé par Stripe</div>
                  </Label>
                </div>
                <div className="flex items-center space-x-3 p-4 border rounded-lg cursor-pointer hover:bg-gray-50" onClick={() => setPaymentMethod('cash')}>
                  <RadioGroupItem value="cash" id="cash" />
                  <Wallet className="h-5 w-5 text-gray-600" />
                  <Label htmlFor="cash" className="flex-1 cursor-pointer">
                    <div className="font-medium">Paiement à la livraison</div>
                    <div className="text-sm text-gray-600">En espèces ou par carte</div>
                  </Label>
                </div>
              </RadioGroup>
            </CardContent>
          </Card>
        </div>

        {/* Order Summary */}
        <div>
          <Card className="sticky top-20">
            <CardHeader>
              <CardTitle>Résumé de la commande</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                {items.map((item) => (
                  <div key={item.id} className="flex justify-between text-sm">
                    <span>{item.quantity}x {item.name}</span>
                    <span className="font-medium">{(item.price * item.quantity).toFixed(2)} €</span>
                  </div>
                ))}
              </div>

              <Separator />

              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span>Sous-total</span>
                  <span data-testid="checkout-subtotal">{subtotal.toFixed(2)} €</span>
                </div>
                <div className="flex justify-between">
                  <span>Frais de livraison</span>
                  <span data-testid="checkout-delivery-fee">{deliveryFee.toFixed(2)} €</span>
                </div>
              </div>

              <Separator />

              <div className="flex justify-between text-lg font-bold">
                <span>Total</span>
                <span className="text-orange-600" data-testid="checkout-total">{total.toFixed(2)} €</span>
              </div>

              <Button
                onClick={handlePlaceOrder}
                disabled={loading}
                className="w-full bg-orange-600 hover:bg-orange-700"
                size="lg"
                data-testid="place-order-button"
              >
                {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                {paymentMethod === 'card' ? 'Procéder au paiement' : 'Passer la commande'}
              </Button>

              <p className="text-xs text-gray-500 text-center">
                En passant commande, vous acceptez nos conditions générales
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default Checkout;

import React, { useState } from 'react';
import { CardElement, useStripe, useElements } from '@stripe/react-stripe-js';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2, Lock, CheckCircle, XCircle } from 'lucide-react';
import { toast } from 'sonner';

const StripeCheckoutForm = ({ clientSecret, commandeId, onSuccess }) => {
  const stripe = useStripe();
  const elements = useElements();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!stripe || !elements) {
      return;
    }

    setLoading(true);
    setError(null);

    const { error: stripeError, paymentIntent } = await stripe.confirmCardPayment(clientSecret, {
      payment_method: {
        card: elements.getElement(CardElement),
      },
    });

    if (stripeError) {
      setError(stripeError.message);
      toast.error(stripeError.message);
      setLoading(false);
      return;
    }

    if (paymentIntent.status === 'succeeded') {
      setSuccess(true);
      toast.success('Paiement réussi!');
      
      // Call backend to confirm payment
      try {
        const response = await fetch(
          `${import.meta.env.VITE_BACKEND_URL}/api/paiements/confirm/${commandeId}`,
          {
            method: 'POST',
            headers: {
              'Authorization': `Bearer ${localStorage.getItem('access_token')}`,
              'Content-Type': 'application/json'
            }
          }
        );

        if (response.ok) {
          setTimeout(() => {
            onSuccess();
          }, 2000);
        }
      } catch (err) {
        console.error('Error confirming payment:', err);
      }
    }

    setLoading(false);
  };

  const CARD_ELEMENT_OPTIONS = {
    style: {
      base: {
        fontSize: '16px',
        color: '#424770',
        '::placeholder': {
          color: '#aab7c4',
        },
        padding: '12px',
      },
      invalid: {
        color: '#9e2146',
      },
    },
  };

  if (success) {
    return (
      <Card>
        <CardContent className="py-10 text-center">
          <CheckCircle className="h-16 w-16 text-green-600 mx-auto mb-4" />
          <h3 className="text-xl font-semibold mb-2">Paiement réussi!</h3>
          <p className="text-gray-600 mb-4">Votre commande a été confirmée.</p>
          <Loader2 className="h-6 w-6 animate-spin text-orange-600 mx-auto" />
          <p className="text-sm text-gray-500 mt-2">Redirection en cours...</p>
        </CardContent>
      </Card>
    );
  }

  return (
    <form onSubmit={handleSubmit}>
      <Card>
        <CardContent className="pt-6 space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Informations de carte</label>
            <div className="p-4 border rounded-md">
              <CardElement options={CARD_ELEMENT_OPTIONS} />
            </div>
          </div>

          {error && (
            <Alert variant="destructive">
              <XCircle className="h-4 w-4" />
              <AlertDescription>{error}</AlertDescription>
            </Alert>
          )}

          <div className="flex items-center space-x-2 text-sm text-gray-600">
            <Lock className="h-4 w-4" />
            <span>Paiement sécurisé par Stripe</span>
          </div>

          <Button
            type="submit"
            disabled={!stripe || loading}
            className="w-full bg-orange-600 hover:bg-orange-700"
            size="lg"
          >
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Traitement en cours...
              </>
            ) : (
              'Payer maintenant'
            )}
          </Button>

          <p className="text-xs text-center text-gray-500">
            En cliquant sur "Payer maintenant", vous autorisez ce paiement
          </p>
        </CardContent>
      </Card>
    </form>
  );
};

export default StripeCheckoutForm;

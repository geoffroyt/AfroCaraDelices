// Configuration d'analytics simple pour DÉLICES AFRO-CARAÏBE
(function() {
    'use strict';
    
    // Analytics maison pour suivre les conversions
    window.DACAnalytics = {
        track: function(event, data) {
            if (typeof data === 'object') {
                data.timestamp = new Date().toISOString();
                data.event = event;
            }
            
            console.log('DAC Analytics:', event, data);
            
            // Ici vous pouvez envoyer les données à votre backend
            this.sendToBackend(data);
        },
        
        sendToBackend: function(data) {
            // Implémentation de l'envoi des données analytiques
            try {
                fetch('/api/analytics', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                }).catch(error => {
                    console.warn('Erreur envoi analytics:', error);
                });
            } catch (error) {
                console.warn('Analytics non disponible:', error);
            }
        },
        
        // Suivi des pages vues
        trackPageView: function(page) {
            this.track('page_view', {
                page: page,
                url: window.location.href,
                referrer: document.referrer
            });
        },
        
        // Suivi des conversions
        trackOrder: function(orderId, amount) {
            this.track('order_completed', {
                order_id: orderId,
                amount: amount,
                currency: 'EUR'
            });
        },
        
        // Suivi des inscriptions
        trackSignup: function(userType) {
            this.track('user_signup', {
                user_type: userType
            });
        }
    };
    
    // Suivi automatique des pages au chargement
    document.addEventListener('DOMContentLoaded', function() {
        DACAnalytics.trackPageView('loading');
    });
    
})();
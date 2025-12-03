// Gestion du chargement pour DÉLICES AFRO-CARAÏBE
(function() {
    'use strict';
    
    var loadingElement = document.getElementById('initial-loading');
    var maxWaitTime = 5000; // 5 secondes maximum
    
    function hideLoadingScreen() {
        if (loadingElement) {
            loadingElement.style.opacity = '0';
            loadingElement.style.transition = 'opacity 0.5s ease';
            
            setTimeout(function() {
                loadingElement.style.display = 'none';
                // Track page load complete
                if (window.DACAnalytics) {
                    DACAnalytics.trackPageView('home');
                }
            }, 500);
        }
    }
    
    function showErrorState() {
        if (loadingElement) {
            loadingElement.innerHTML = `
                <div style="text-align: center; color: var(--error-color);">
                    <div style="font-size: 48px; margin-bottom: 16px;">😔</div>
                    <h3 style="margin-bottom: 8px;">Problème de chargement</h3>
                    <p>Veuillez rafraîchir la page ou réessayer plus tard</p>
                    <button onclick="window.location.reload()" 
                            style="margin-top: 16px; padding: 10px 20px; background: var(--primary-color); color: white; border: none; border-radius: 6px; cursor: pointer;">
                        Rafraîchir
                    </button>
                </div>
            `;
        }
    }
    
    // Cacher le chargement quand la page est complètement chargée
    window.addEventListener('load', function() {
        setTimeout(hideLoadingScreen, 1000);
    });
    
    // Fallback - cacher après le temps maximum
    var timeoutId = setTimeout(function() {
        if (loadingElement && loadingElement.style.display !== 'none') {
            console.warn('Chargement prolongé, masquage forcé');
            hideLoadingScreen();
        }
    }, maxWaitTime);
    
    // Gestion des erreurs de chargement
    window.addEventListener('error', function(e) {
        console.error('Erreur de chargement DÉLICES AFRO-CARAÏBE:', e.error);
        clearTimeout(timeoutId);
        showErrorState();
    });
    
    // Détection de React (si React est chargé, cacher le loading)
    function checkReactLoaded() {
        if (window.React || (document.getElementById('root') && document.getElementById('root').children.length > 0)) {
            clearTimeout(timeoutId);
            hideLoadingScreen();
            return true;
        }
        return false;
    }
    
    // Vérifier périodiquement si React est chargé
    var checkInterval = setInterval(function() {
        if (checkReactLoaded()) {
            clearInterval(checkInterval);
        }
    }, 100);
    
    // Arrêter la vérification après 10 secondes
    setTimeout(function() {
        clearInterval(checkInterval);
    }, 10000);
    
})();
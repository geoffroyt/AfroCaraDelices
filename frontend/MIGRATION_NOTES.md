# Migration CRA/CRACO → Vite (Tailwind + Proxy API)

- Scripts: `npm run dev`, `npm run build`, `npm run preview`
- Entrée: `index.html` (racine) + `src/main.jsx`
- Alias: `@` → `src`
- Proxy: `/api` → `http://localhost:8000` (voir `vite.config.js`)
- Env: `process.env.REACT_APP_*` → `import.meta.env.VITE_*`
- Tailwind: content = ['./index.html', './src/**/*.{js,jsx,ts,tsx}']

Fichiers modifiés (env vars):
- src/components/payments/StripeCheckoutForm.js
- src/pages/admin/Dashboard.js
- src/pages/admin/UsersManagement.js
- src/pages/admin/Validations.js
- src/pages/client/Checkout.js
- src/pages/restaurateur/AddPlat.js
- src/services/api.js

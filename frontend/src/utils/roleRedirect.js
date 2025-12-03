/**
 * Get the appropriate redirect path based on user role
 * @param {Object} user - User object with role property
 * @returns {string} - Redirect path
 */
export const getRoleBasedRedirectPath = (user) => {
  if (!user || !user.role) {
    return '/client/explorer'; // default fallback
  }

  switch (user.role) {
    case 'restaurateur':
      return '/restaurateur/dashboard';
    case 'livreur':
      return '/livreur/dashboard';
    case 'admin':
      return '/admin/dashboard';
    case 'client':
    default:
      return '/client/explorer';
  }
};
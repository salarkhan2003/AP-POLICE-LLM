/**
 * Authentication utilities for the frontend.
 */

export interface User {
  id: string;
  username: string;
  role: string;
}

/**
 * Check if user is authenticated.
 */
export function isAuthenticated(): boolean {
  if (typeof window === "undefined") return false;
  return localStorage.getItem("auth_token") !== null;
}

/**
 * Get stored user data.
 */
export function getUser(): User | null {
  if (typeof window === "undefined") return null;
  const userData = localStorage.getItem("user");
  return userData ? JSON.parse(userData) : null;
}

/**
 * Store user data.
 */
export function setUser(user: User) {
  if (typeof window !== "undefined") {
    localStorage.setItem("user", JSON.stringify(user));
  }
}

/**
 * Clear authentication data.
 */
export function logout() {
  if (typeof window !== "undefined") {
    localStorage.removeItem("auth_token");
    localStorage.removeItem("user");
  }
}

/**
 * Check if user has required role.
 */
export function hasRole(requiredRole: string): boolean {
  const user = getUser();
  if (!user) return false;

  const roleHierarchy: Record<string, number> = {
    constable: 0,
    si: 1,
    inspector: 2,
    sp_dsp: 3,
    admin: 4,
  };

  const userLevel = roleHierarchy[user.role] ?? -1;
  const requiredLevel = roleHierarchy[requiredRole] ?? -1;

  return userLevel >= requiredLevel;
}

'use client';

import { useAuth } from './auth-provider';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Authentication functions using custom AuthProvider
 *
 * This provides a simple interface for login/logout
 * that works with our JWT-based backend
 */

// Sign in with email and password
export const signIn = async (email: string, password: string) => {
  try {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        username: email, // FastAPI OAuth2 uses 'username' field
        password,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return {
        success: false,
        error: errorData.detail || 'Invalid credentials',
      };
    }

    const data = await response.json();
    
    // Backend returns { access_token, token_type, user }
    return { success: true, data: { token: data.access_token, user: data.user } };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : 'An unexpected error occurred',
    };
  }
};

// Sign up with email and password
export const signUp = async (email: string, password: string, name?: string) => {
  try {
    // Send as JSON body to match Pydantic model
    const response = await fetch(`${API_BASE_URL}/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email,
        password,
        name: name || undefined, // Send undefined if empty to use Pydantic default
      }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      // Extract error message safely - handle both string and array formats
      const errorMessage = typeof errorData.detail === 'string' 
        ? errorData.detail 
        : Array.isArray(errorData.detail)
          ? errorData.detail.map((e: { msg?: string; message?: string }) => e.msg || e.message).join(', ')
          : errorData.message || 'Failed to create account';
      
      return {
        success: false,
        error: errorMessage,
      };
    }

    const data = await response.json();
    
    // Auto-login after signup
    return await signIn(email, password);
  } catch (error) {
    // Safely extract error message
    const errorMessage = error instanceof Error 
      ? error.message 
      : 'An unexpected error occurred';
    
    return {
      success: false,
      error: errorMessage,
    };
  }
};

// Sign out current session
export const signOut = async () => {
  // No server-side logout needed for JWT
  // Just clear client session
};

// Get current session - uses our custom hook
export const useSession = () => {
  const { session, isLoading } = useAuth();
  return { data: session, isPending: isLoading };
};

// Get current user from session
export const getCurrentUser = async () => {
  try {
    const storedSession = localStorage.getItem('session');
    if (!storedSession) {
      return null;
    }
    const session = JSON.parse(storedSession);
    return session.user;
  } catch (error) {
    console.error('Get session error:', error);
    return null;
  }
};

// Export useAuth for direct access
export { useAuth };

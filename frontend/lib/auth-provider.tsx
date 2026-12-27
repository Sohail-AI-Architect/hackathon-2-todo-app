'use client';

import { createContext, useContext, useMemo, useSyncExternalStore, ReactNode } from 'react';
import { useRouter } from 'next/navigation';

interface User {
  id: string;
  email: string;
  name?: string;
}

interface Session {
  user: User;
  token: string;
}

interface AuthContextType {
  session: Session | null;
  isLoading: boolean;
  login: (token: string, user: User) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

function subscribe(onChange: () => void) {
  window.addEventListener('storage', onChange);
  window.addEventListener('session-change', onChange);
  return () => {
    window.removeEventListener('storage', onChange);
    window.removeEventListener('session-change', onChange);
  };
}

function readSession() {
  try {
    return localStorage.getItem('session');
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  // Return a stable primitive snapshot and reserve undefined for server rendering.
  const raw = useSyncExternalStore<string | null | undefined>(subscribe, readSession, () => undefined);
  const isLoading = raw === undefined;
  const session = useMemo<Session | null>(() => {
    if (!raw) return null;
    try {
      const parsed = JSON.parse(raw);
      return parsed?.user && typeof parsed.token === 'string' ? parsed : null;
    } catch {
      return null;
    }
  }, [raw]);

  const login = (token: string, user: User) => {
    const newSession = { user, token };
    localStorage.setItem('session', JSON.stringify(newSession));
    window.dispatchEvent(new Event('session-change'));
  };

  const logout = () => {
    localStorage.removeItem('session');
    window.dispatchEvent(new Event('session-change'));
    router.push('/login');
  };

  return (
    <AuthContext.Provider value={{ session, isLoading, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

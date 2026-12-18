 'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { LogOut, User } from 'lucide-react';
import { useAuth } from '@/lib/auth-provider';
import { ThemeToggle } from '@/components/providers/theme-toggle';

interface DashboardLayoutProps {
  children: React.ReactNode;
}

export default function DashboardLayout({ children }: DashboardLayoutProps) {
  const { session, isLoading, logout } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !session) {
      router.push('/login');
    }
  }, [session, isLoading, router]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="card glass-panel text-center">
          <div className="animate-spin rounded-full h-14 w-14 border-b-2 border-[var(--gold)] mx-auto"></div>
          <p className="mt-6 text-base text-[var(--muted)] font-medium">Loading your workspace...</p>
        </div>
      </div>
    );
  }

  if (!session) return null;

  const handleLogout = async () => {
    await logout();
    router.push('/login');
  };

  return (
    <div className="min-h-screen">
      <header className="sticky top-0 z-50 border-b border-[var(--border)] bg-[var(--bg-elev)]/75 backdrop-blur-xl">
        <div className="mx-auto flex h-[72px] max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <Link href="/dashboard" className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[var(--border-strong)] bg-[var(--gold-soft)] text-[var(--gold)] font-semibold">T</div>
            <div>
              <h1 className="text-xl font-semibold tracking-tight text-[var(--text)]">TaskFlow</h1>
              <p className="hidden text-[11px] text-[var(--muted)] sm:block">Premium task workspace</p>
            </div>
          </Link>

          <div className="flex items-center gap-2 sm:gap-3">
            <Link href="/chat" className="btn-secondary !px-4 !py-2 text-sm">AI chat</Link>
            <div className="hidden md:flex items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface)] px-3 py-2">
              <User className="h-4 w-4 text-[var(--muted)]" />
              <span className="max-w-[180px] truncate text-sm text-[var(--muted)]">{session.user.email}</span>
            </div>
            <ThemeToggle />
            <button
              onClick={handleLogout}
              className="inline-flex items-center gap-2 rounded-full border border-[var(--border)] bg-[var(--surface)] px-4 py-2.5 text-sm font-medium text-[var(--text)] transition hover:bg-[var(--surface-hover)]"
              aria-label="Sign out"
            >
              <LogOut className="h-4 w-4" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">{children}</main>

      <footer className="border-t border-[var(--border)] bg-[var(--bg-elev)]/40">
        <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
          <p className="text-center text-sm text-[var(--muted)]">? {new Date().getFullYear()} TaskFlow. Built with Next.js & FastAPI.</p>
        </div>
      </footer>
    </div>
  );
}

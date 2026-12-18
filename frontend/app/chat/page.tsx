'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth-provider';
import ChatInterface from '@/components/chat/ChatInterface';
import { ThemeToggle } from '@/components/providers/theme-toggle';
import Link from 'next/link';

/**
 * Chat Page - Protected Route
 *
 * AI Todo Chatbot interface for natural language task management.
 * Redirects to login if not authenticated.
 */

export default function ChatPage() {
  const router = useRouter();
  const { session, isLoading } = useAuth();
  const [userId, setUserId] = useState<string | null>(null);

  // Redirect to login if not authenticated
  useEffect(() => {
    if (!isLoading && !session) {
      router.push('/login');
    }

    // Extract user_id from session
    if (session) {
      setUserId(session.user.id);
    }
  }, [session, isLoading, router]);

  // Show loading state while checking authentication
  if (isLoading || !userId) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-gray-50 to-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-teal-600 mx-auto"></div>
          <p className="mt-6 text-lg text-gray-600 font-medium">Loading your chat...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-20 border-b border-[var(--border)] bg-[var(--bg-elev)]/75 backdrop-blur-xl">
        <div className="mx-auto flex h-[72px] w-full max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <Link href="/dashboard" className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-[var(--border-strong)] bg-[var(--gold-soft)] text-[var(--gold)] font-semibold">T</div>
              <div>
                <h1 className="text-xl font-semibold tracking-tight text-[var(--text)]">AI Todo Assistant</h1>
                <p className="text-[11px] text-[var(--muted)]">TaskFlow chat workspace</p>
              </div>
            </Link>
          </div>
          <div className="flex items-center gap-3">
            <Link href="/dashboard" className="btn-secondary !px-4 !py-2 text-sm">Dashboard</Link>
            <ThemeToggle />
          </div>
        </div>
      </header>

      <main className="flex-1 flex items-center justify-center p-4 sm:p-6 lg:p-8">
        <div className="w-full">
          <ChatInterface userId={userId} />
        </div>
      </main>
    </div>
  );
}

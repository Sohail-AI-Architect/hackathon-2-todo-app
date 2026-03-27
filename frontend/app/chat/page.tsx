'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth-provider';
import ChatInterface from '@/components/chat/ChatInterface';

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
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex flex-col">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200 flex-shrink-0">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-gradient-to-br from-teal-500 to-teal-600 rounded-xl flex items-center justify-center shadow-sm">
                <span className="text-white font-bold text-lg">💬</span>
              </div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-teal-600 to-teal-500 bg-clip-text text-transparent">
                AI Todo Assistant
              </h1>
            </div>

            {/* User info could go here */}
          </div>
        </div>
      </header>

      {/* Main Chat Interface */}
      <main className="flex-1 flex items-center justify-center p-4 sm:p-6 lg:p-8">
        <div className="w-full">
          <ChatInterface userId={userId} />
        </div>
      </main>
    </div>
  );
}

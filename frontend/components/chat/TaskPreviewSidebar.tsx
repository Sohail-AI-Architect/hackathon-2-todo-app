'use client';

/**
 * TaskPreviewSidebar Component
 * 
 * Live task preview sidebar that displays alongside the chat interface.
 * Shows pending task count and recent tasks, updating in real-time
 * as the AI performs actions via chat commands.
 * 
 * Features:
 * - Displays pending task count
 * - Shows recent tasks list
 * - Auto-updates after chat actions
 * - Collapsible/expandable design
 * - Visual task status indicators
 */

import React, { useState, useEffect, useCallback } from 'react';
import { CheckCircle, Circle, X, ChevronLeft, ListTodo } from 'lucide-react';

export interface Task {
  id: number;
  title: string;
  status: 'pending' | 'completed';
  createdAt: Date;
  updatedAt?: Date;
}

export interface TaskPreviewSidebarProps {
  /** API base URL for fetching tasks */
  apiBaseUrl?: string;
  /** Authenticated user ID */
  userId?: string;
  /** Maximum number of tasks to display */
  maxTasks?: number;
  /** Callback when sidebar toggle is clicked */
  onToggle?: (isOpen: boolean) => void;
  /** Initial open/closed state */
  defaultOpen?: boolean;
}

export const TaskPreviewSidebar: React.FC<TaskPreviewSidebarProps> = ({
  apiBaseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  userId,
  maxTasks = 10,
  onToggle,
  defaultOpen = true,
}) => {
  const [isOpen, setIsOpen] = useState(defaultOpen);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [pendingCount, setPendingCount] = useState(0);

  /**
   * Fetch tasks from backend
   */
  const fetchTasks = useCallback(async () => {
    if (!userId) return;

    setIsLoading(true);
    try {
      // TODO: Implement actual API call to fetch tasks
      console.log('Fetching tasks for user:', userId, 'from', apiBaseUrl);

      // Stub implementation - will be replaced with actual API call
      const stubTasks: Task[] = [
        {
          id: 1,
          title: 'Sample task 1',
          status: 'pending',
          createdAt: new Date(),
        },
        {
          id: 2,
          title: 'Sample task 2',
          status: 'completed',
          createdAt: new Date(),
        },
      ];

      setTasks(stubTasks.slice(0, maxTasks));
      setPendingCount(stubTasks.filter((t) => t.status === 'pending').length);
    } catch (error) {
      console.error('Failed to fetch tasks:', error);
    } finally {
      setIsLoading(false);
    }
  }, [apiBaseUrl, userId, maxTasks]);

  // Load tasks on mount and when userId changes
  useEffect(() => {
    if (userId && isOpen) {
      void fetchTasks();
    }
  }, [userId, isOpen, fetchTasks]);

  /**
   * Toggle sidebar visibility
   */
  const handleToggle = () => {
    const newState = !isOpen;
    setIsOpen(newState);
    onToggle?.(newState);
  };

  /**
   * Refresh tasks manually
   */
  const handleRefresh = () => {
    fetchTasks();
  };

  return (
    <>
      {/* Toggle Button (when sidebar is closed) */}
      {!isOpen && (
        <button
          onClick={handleToggle}
          className="fixed right-0 top-1/2 -translate-y-1/2 z-50 p-2 bg-blue-600 text-white rounded-l-lg shadow-lg hover:bg-blue-700 transition-colors"
          title="Open task preview"
        >
          <ChevronLeft className="w-5 h-5" />
        </button>
      )}

      {/* Sidebar */}
      <aside
        className={`fixed right-0 top-0 h-full bg-white dark:bg-gray-900 border-l border-gray-200 dark:border-gray-700 shadow-lg transition-all duration-300 z-40 ${
          isOpen ? 'w-80' : 'w-0'
        } overflow-hidden`}
      >
        <div className="w-80 h-full flex flex-col">
          {/* Header */}
          <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200 dark:border-gray-700">
            <div className="flex items-center gap-2">
              <ListTodo className="w-5 h-5 text-blue-600" />
              <h2 className="font-semibold text-gray-900 dark:text-white">
                Tasks Preview
              </h2>
            </div>
            <div className="flex items-center gap-1">
              {/* Refresh button */}
              <button
                onClick={handleRefresh}
                disabled={isLoading}
                className="p-1 hover:bg-gray-100 dark:hover:bg-gray-800 rounded transition-colors"
                title="Refresh tasks"
              >
                <svg
                  className={`w-4 h-4 text-gray-600 dark:text-gray-400 ${
                    isLoading ? 'animate-spin' : ''
                  }`}
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
                  />
                </svg>
              </button>
              {/* Close button */}
              <button
                onClick={handleToggle}
                className="p-1 hover:bg-gray-100 dark:hover:bg-gray-800 rounded transition-colors"
                title="Close sidebar"
              >
                <X className="w-4 h-4 text-gray-600 dark:text-gray-400" />
              </button>
            </div>
          </div>

          {/* Pending Count Summary */}
          <div className="px-4 py-3 bg-blue-50 dark:bg-blue-900/20 border-b border-gray-200 dark:border-gray-700">
            <div className="flex items-center justify-between">
              <span className="text-sm text-gray-600 dark:text-gray-400">
                Pending Tasks
              </span>
              <span className="text-lg font-bold text-blue-600 dark:text-blue-400">
                {pendingCount}
              </span>
            </div>
          </div>

          {/* Tasks List */}
          <div className="flex-1 overflow-y-auto p-4 space-y-2">
            {isLoading ? (
              <div className="flex items-center justify-center py-8 text-gray-500 dark:text-gray-400">
                <svg className="animate-spin h-5 w-5 mr-2" viewBox="0 0 24 24">
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                    fill="none"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                Loading tasks...
              </div>
            ) : tasks.length === 0 ? (
              <div className="text-center py-8 text-gray-500 dark:text-gray-400">
                <ListTodo className="w-12 h-12 mx-auto mb-2 opacity-50" />
                <p className="text-sm">No tasks yet</p>
                <p className="text-xs mt-1">Ask the AI to add a task!</p>
              </div>
            ) : (
              tasks.map((task) => (
                <div
                  key={task.id}
                  className="flex items-start gap-3 p-3 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
                >
                  {task.status === 'completed' ? (
                    <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" />
                  ) : (
                    <Circle className="w-5 h-5 text-gray-400 flex-shrink-0 mt-0.5" />
                  )}
                  <div className="flex-1 min-w-0">
                    <p
                      className={`text-sm ${
                        task.status === 'completed'
                          ? 'line-through text-gray-500 dark:text-gray-400'
                          : 'text-gray-900 dark:text-white'
                      }`}
                    >
                      {task.title}
                    </p>
                    <span className="text-xs text-gray-500 dark:text-gray-400">
                      #{task.id}
                    </span>
                  </div>
                </div>
              ))
            )}
          </div>

          {/* Footer */}
          <div className="px-4 py-3 border-t border-gray-200 dark:border-gray-700 text-xs text-gray-500 dark:text-gray-400 text-center">
            Showing up to {maxTasks} tasks
          </div>
        </div>
      </aside>

      {/* Overlay (when sidebar is open on mobile) */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/20 z-30 lg:hidden"
          onClick={handleToggle}
        />
      )}
    </>
  );
};

export default TaskPreviewSidebar;

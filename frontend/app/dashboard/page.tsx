'use client';

import { useState, useEffect, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import { Task, getTasks, toggleComplete, deleteTask, updateTask } from '@/lib/api';
import { useAuth } from '@/lib/auth-provider';
import { RefreshCw } from 'lucide-react';
import TaskForm from '@/components/todo/TaskForm';
import TaskList from '@/components/todo/TaskList';
import Analytics from '@/components/todo/Analytics';
import DeleteConfirmModal from '@/components/todo/DeleteConfirmModal';

/**
 * Dashboard Page - Modern Redesign
 *
 * Main task management interface with full CRUD integration.
 * Features:
 * - Welcome back message with user name
 * - Clean vertical list view for tasks
 * - Progress analytics with charts
 * - Collapsible task form
 * - Loading, error, and empty states
 * - Optimistic updates for better UX
 * - Error rollback on API failures
 * - Auto-refresh after mutations
 */

export default function DashboardPage() {
  const router = useRouter();
  const { session } = useAuth();

  // Task state
  const [tasks, setTasks] = useState<Task[]>([]);

  // UI state
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [isFormCollapsed, setIsFormCollapsed] = useState(true);

  // Optimistic update tracking
  const [pendingToggleIds, setPendingToggleIds] = useState<Set<string>>(new Set());
  const [pendingDeleteIds, setPendingDeleteIds] = useState<Set<string>>(new Set());
  const [pendingUpdateIds, setPendingUpdateIds] = useState<Set<string>>(new Set());

  // Edit mode state
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  // Delete confirmation state
  const [deleteTaskId, setDeleteTaskId] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  /**
   * Fetch tasks from API
   */
  const fetchTasks = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await getTasks();

      if (response.error) {
        setError(response.error || 'Failed to load tasks');
        setTasks([]);
        return;
      }

      if (response.data) {
        setTasks(response.data);
      }
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(errorMessage);
      setTasks([]);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  /**
   * Handle manual refresh
   */
  const handleRefresh = useCallback(async () => {
    setIsRefreshing(true);
    await fetchTasks();
  }, [fetchTasks]);

  /**
   * Initial fetch on mount
   */
  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  /**
   * Handle task creation/edit success
   * Refreshes the task list
   */
  const handleTaskSaved = useCallback(() => {
    fetchTasks();
    setEditingTask(null);
  }, [fetchTasks]);

  /**
   * Handle edit button click
   */
  const handleEdit = useCallback((task: Task) => {
    setEditingTask(task);
    // Scroll to form
    const formElement = document.getElementById('task-form-section');
    formElement?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, []);

  /**
   * Close edit mode
   */
  const handleCloseEdit = useCallback(() => {
    setEditingTask(null);
  }, []);

  /**
   * Toggle task completion with optimistic update
   */
  const handleToggle = useCallback(async (id: string) => {
    // Prevent duplicate toggles
    if (pendingToggleIds.has(id)) {
      return;
    }

    // Find the task to toggle
    const taskToToggle = tasks.find((task) => task.id === id);
    if (!taskToToggle) {
      return;
    }

    // Optimistic update: immediately update UI
    setTasks((prevTasks) =>
      prevTasks.map((task) =>
        task.id === id
          ? { ...task, completed: !task.completed }
          : task
      )
    );

    // Track pending toggle
    setPendingToggleIds((prev) => new Set(prev).add(id));

    try {
      // Call API to toggle completion
      const response = await toggleComplete(id);

      if (response.error) {
        // Revert optimistic update on error
        setTasks((prevTasks) =>
          prevTasks.map((task) =>
            task.id === id
              ? { ...task, completed: taskToToggle.completed }
              : task
          )
        );
        setError(response.error || 'Failed to update task');
        return;
      }

      // Update with server response to ensure consistency
      if (response.data) {
        setTasks((prevTasks) =>
          prevTasks.map((task) =>
            task.id === id ? response.data! : task
          )
        );
      }
    } catch (err) {
      // Revert optimistic update on error
      setTasks((prevTasks) =>
        prevTasks.map((task) =>
          task.id === id
            ? { ...task, completed: taskToToggle.completed }
            : task
        )
      );
      const errorMessage = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(errorMessage);
    } finally {
      // Remove from pending toggles
      setPendingToggleIds((prev) => {
        const next = new Set(prev);
        next.delete(id);
        return next;
      });
    }
  }, [tasks, pendingToggleIds]);

  /**
   * Open delete confirmation modal
   */
  const handleDeleteClick = useCallback((id: string) => {
    setDeleteTaskId(id);
  }, []);

  /**
   * Close delete confirmation modal
   */
  const handleDeleteCancel = useCallback(() => {
    setDeleteTaskId(null);
  }, []);

  /**
   * Confirm and execute delete with optimistic update
   */
  const handleDeleteConfirm = useCallback(async () => {
    if (!deleteTaskId) return;

    const idToDelete = deleteTaskId;
    const taskToDelete = tasks.find((task) => task.id === idToDelete);

    if (!taskToDelete) {
      setDeleteTaskId(null);
      return;
    }

    // Optimistic update: remove from UI immediately
    setTasks((prevTasks) => prevTasks.filter((task) => task.id !== idToDelete));
    setPendingDeleteIds((prev) => new Set(prev).add(idToDelete));
    setIsDeleting(true);
    setDeleteTaskId(null);

    try {
      const response = await deleteTask(idToDelete);

      if (response.error) {
        // Revert optimistic update on error
        setTasks((prevTasks) => [...prevTasks, taskToDelete]);
        setError(response.error || 'Failed to delete task. Please try again.');
        return;
      }

      // Success - task is already removed from UI
    } catch (err) {
      // Revert optimistic update on error
      setTasks((prevTasks) => [...prevTasks, taskToDelete]);
      const errorMessage = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(errorMessage);
    } finally {
      setIsDeleting(false);
      setPendingDeleteIds((prev) => {
        const next = new Set(prev);
        next.delete(idToDelete);
        return next;
      });
    }
  }, [deleteTaskId, tasks]);

  /**
   * Handle task update with optimistic update
   */
  const handleUpdateTask = useCallback(async (id: string, data: { title: string; description?: string }) => {
    // Prevent duplicate updates
    if (pendingUpdateIds.has(id)) {
      return;
    }

    // Find the original task
    const originalTask = tasks.find((task) => task.id === id);
    if (!originalTask) {
      return;
    }

    // Optimistic update: immediately update UI
    setTasks((prevTasks) =>
      prevTasks.map((task) =>
        task.id === id
          ? { ...task, ...data, updated_at: new Date().toISOString() }
          : task
      )
    );

    // Track pending update
    setPendingUpdateIds((prev) => new Set(prev).add(id));

    try {
      const response = await updateTask(id, data);

      if (response.error) {
        // Revert optimistic update on error
        setTasks((prevTasks) =>
          prevTasks.map((task) =>
            task.id === id ? originalTask : task
          )
        );
        setError(response.error || 'Failed to update task. Please try again.');
        return;
      }

      // Update with server response to ensure consistency
      if (response.data) {
        setTasks((prevTasks) =>
          prevTasks.map((task) =>
            task.id === id ? response.data! : task
          )
        );
      }
    } catch (err) {
      // Revert optimistic update on error
      setTasks((prevTasks) =>
        prevTasks.map((task) =>
          task.id === id ? originalTask : task
        )
      );
      const errorMessage = err instanceof Error ? err.message : 'An unexpected error occurred';
      setError(errorMessage);
    } finally {
      // Remove from pending updates
      setPendingUpdateIds((prev) => {
        const next = new Set(prev);
        next.delete(id);
        return next;
      });
    }
  }, [tasks, pendingUpdateIds]);

  /**
   * Scroll to task form
   */
  const scrollToForm = useCallback(() => {
    const formElement = document.getElementById('task-form-section');
    formElement?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }, []);

  // Get the task being deleted for the confirmation modal
  const taskBeingDeleted = deleteTaskId ? tasks.find((t) => t.id === deleteTaskId) : null;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">My Tasks</h1>
          <p className="text-gray-600 mt-1">
            {tasks.length} {tasks.length === 1 ? 'task' : 'tasks'} •{' '}
            {tasks.filter((t) => t.completed).length} completed
          </p>
        </div>

        {/* Quick Stats */}
        <div className="flex items-center gap-4">
          <div className="text-center px-4 py-2 bg-blue-50 rounded-lg">
            <div className="text-2xl font-bold text-blue-600">
              {tasks.filter((t) => !t.completed).length}
            </div>
            <div className="text-xs text-blue-700">Pending</div>
          </div>
          <div className="text-center px-4 py-2 bg-green-50 rounded-lg">
            <div className="text-2xl font-bold text-green-600">
              {tasks.filter((t) => t.completed).length}
            </div>
            <div className="text-xs text-green-700">Done</div>
          </div>
        </div>
      </div>

      {/* Error Alert */}
      {error && (
        <div
          className="p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3"
          role="alert"
          aria-live="polite"
        >
          <svg
            className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
            />
          </svg>
          <div className="flex-1">
            <h3 className="text-sm font-medium text-red-800">Error</h3>
            <p className="text-sm text-red-700 mt-1">{error}</p>
          </div>
          <button
            onClick={() => setError(null)}
            type="button"
            className="text-red-500 hover:text-red-700 focus:outline-none"
            aria-label="Dismiss error"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      )}

      {/* Create/Edit Task Form */}
      <section id="task-form-section" aria-labelledby="form-heading">
        <h2 id="form-heading" className="sr-only">
          {editingTask ? 'Edit Task' : 'Create New Task'}
        </h2>
        <TaskForm
          onSuccess={handleTaskSaved}
          onCancel={editingTask ? handleCloseEdit : undefined}
          editTask={editingTask}
          onCloseEdit={handleCloseEdit}
        />
      </section>

      {/* Task List Section */}
      <section aria-labelledby="tasks-heading">
        <div className="flex items-center justify-between mb-4">
          <h2 id="tasks-heading" className="text-xl font-semibold text-gray-900">
            Your Tasks
          </h2>

          {/* Refresh Button */}
          <button
            onClick={fetchTasks}
            disabled={isLoading}
            type="button"
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            aria-label="Refresh task list"
          >
            <svg
              className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`}
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"
              />
            </svg>
            Refresh
          </button>
        </div>

        <TaskList
          tasks={tasks}
          onToggle={handleToggle}
          onDelete={handleDeleteClick}
          onEdit={handleEdit}
          isLoading={isLoading}
          error={error}
          onRetry={fetchTasks}
          onAddTask={scrollToForm}
        />
      </section>

      {/* Delete Confirmation Modal */}
      <DeleteConfirmModal
        isOpen={!!deleteTaskId}
        taskTitle={taskBeingDeleted?.title || ''}
        onConfirm={handleDeleteConfirm}
        onCancel={handleDeleteCancel}
        isDeleting={isDeleting}
      />

      {/* Floating Chat Button - Fixed Bottom Right */}
      <button
        onClick={() => router.push('/chat')}
        className="fixed bottom-6 right-6 z-50 group flex items-center gap-3 bg-gradient-to-r from-teal-600 to-teal-500 text-white px-5 py-3.5 rounded-full shadow-lg hover:shadow-xl hover:from-teal-700 hover:to-teal-600 transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-teal-500 focus:ring-offset-2"
        aria-label="Open AI Assistant Chat"
      >
        <svg
          className="w-6 h-6"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
          />
        </svg>
        <span className="font-semibold text-sm hidden sm:inline">AI Assistant</span>
        <span className="absolute -top-1 -right-1 flex h-3 w-3">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-white opacity-75"></span>
          <span className="relative inline-flex rounded-full h-3 w-3 bg-white/50"></span>
        </span>
      </button>
    </div>
  );
}

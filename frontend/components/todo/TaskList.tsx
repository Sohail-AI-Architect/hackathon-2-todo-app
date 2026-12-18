'use client';

import { Task } from '@/lib/api';
import { Check, Pencil, Trash2, Calendar } from 'lucide-react';

/**
 * TaskList Component - Modern List View
 *
 * Renders tasks in a clean vertical list with professional styling.
 * Features:
 * - Clean vertical list with subtle separators
 * - Checkbox, title, description, date, and actions in each row
 * - Empty state with friendly illustration
 * - Loading state with skeleton loaders
 * - Error state with retry option
 */

interface TaskListProps {
  tasks: Task[] | null;
  onToggle: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit: (task: Task) => void;
  isLoading?: boolean;
  error?: string | null;
  onRetry?: () => void;
  onAddTask?: () => void;
}

/**
 * Skeleton Loader Component
 */
function TaskSkeleton() {
  return (
    <div className="bg-white rounded-xl border border-slate-100 p-4 animate-pulse">
      <div className="flex items-center gap-3">
        <div className="w-5 h-5 bg-slate-200 rounded" />
        <div className="flex-1 h-4 bg-slate-200 rounded w-1/3" />
        <div className="h-3 bg-slate-200 rounded w-20" />
      </div>
    </div>
  );
}

/**
 * Empty State Component
 */
function EmptyState({ onAddTask }: { onAddTask?: () => void }) {
  return (
    <div className="text-center py-16 px-4">
      {/* Illustration */}
      <div className="mx-auto w-24 h-24 bg-gradient-to-br from-green-100 to-emerald-100 rounded-full flex items-center justify-center mb-6 shadow-sm">
        <div className="text-4xl">☕</div>
      </div>
      <h3 className="text-xl font-bold text-gray-900 mb-2">
        All done for today. Time to relax.
      </h3>
      <p className="text-gray-500 mb-6 max-w-md mx-auto">
        You&apos;ve completed all your tasks. Take a break and come back when you&apos;re ready to add more.
      </p>
      {onAddTask && (
        <button
          onClick={onAddTask}
          className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-blue-500 to-blue-600 text-white font-medium rounded-xl hover:from-blue-600 hover:to-blue-700 transition-all duration-200 shadow-md hover:shadow-lg"
        >
          <span>+</span> Add Your First Task
        </button>
      )}
    </div>
  );
}

/**
 * Error State Component
 */
function ErrorState({ error, onRetry }: { error: string; onRetry?: () => void }) {
  return (
    <div className="text-center py-12 px-4 bg-red-50 rounded-xl border border-red-200">
      <div className="mx-auto w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mb-4">
        <svg className="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      </div>
      <h3 className="text-lg font-semibold text-red-800 mb-2">Oops! Something went wrong</h3>
      <p className="text-red-600 mb-4">{error}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
        >
          Try Again
        </button>
      )}
    </div>
  );
}

export default function TaskList({ tasks, onToggle, onDelete, onEdit, isLoading, error, onRetry, onAddTask }: TaskListProps) {
  // Format date to readable string
  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  // Loading state
  if (isLoading) {
    return (
      <div className="space-y-3">
        {[1, 2, 3, 4].map((i) => (
          <TaskSkeleton key={i} />
        ))}
      </div>
    );
  }

  // Error state
  if (error) {
    return <ErrorState error={error} onRetry={onRetry} />;
  }

  // Empty state
  if (!tasks || tasks.length === 0) {
    return <EmptyState onAddTask={onAddTask} />;
  }

  return (
    <div className="space-y-2">
      {tasks.map((task) => (
        <div
          key={task.id}
          className={`
            group bg-white rounded-xl border transition-all duration-200
            hover:shadow-md hover:border-blue-200
            ${task.completed ? 'bg-green-50/30 border-green-200' : 'border-slate-100'}
          `}
        >
          <div className="p-4">
            <div className="flex items-center gap-3">
              {/* Checkbox */}
              <button
                onClick={() => onToggle(task.id)}
                type="button"
                role="checkbox"
                aria-checked={task.completed}
                aria-label={task.completed ? 'Mark as incomplete' : 'Mark as complete'}
                className={`
                  flex-shrink-0 w-5 h-5 rounded border-2 
                  transition-all duration-200
                  focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
                  flex items-center justify-center
                  ${task.completed
                    ? 'bg-gradient-to-br from-green-400 to-green-500 border-green-500'
                    : 'bg-white border-slate-300 hover:border-green-400'
                  }
                `}
              >
                {task.completed && (
                  <Check className="w-3.5 h-3.5 text-white" />
                )}
              </button>

              {/* Title and Description */}
              <div className="flex-1 min-w-0">
                <h3
                  className={`
                    text-base font-semibold truncate
                    transition-all duration-200
                    ${task.completed
                      ? 'text-gray-400 line-through'
                      : 'text-gray-900'
                    }
                  `}
                >
                  {task.title}
                </h3>
                {task.description && task.description.trim() && (
                  <p
                    className={`
                      text-sm truncate mt-0.5
                      ${task.completed ? 'text-gray-400' : 'text-gray-500'}
                    `}
                  >
                    {task.description}
                  </p>
                )}
              </div>

              {/* Date */}
              <div className="hidden sm:flex items-center gap-1.5 text-xs text-gray-400">
                <Calendar className="w-3.5 h-3.5" />
                <span>{formatDate(task.created_at)}</span>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                {/* Edit Button */}
                <button
                  onClick={() => onEdit(task)}
                  type="button"
                  className="
                    p-2 rounded-lg text-gray-400 
                    hover:text-blue-600 hover:bg-blue-50 
                    transition-all duration-200
                    focus:outline-none focus:ring-2 focus:ring-blue-500
                  "
                  aria-label="Edit task"
                >
                  <Pencil className="w-4 h-4" />
                </button>

                {/* Delete Button */}
                <button
                  onClick={() => onDelete(task.id)}
                  type="button"
                  className="
                    p-2 rounded-lg text-gray-400 
                    hover:text-red-600 hover:bg-red-50 
                    transition-all duration-200
                    focus:outline-none focus:ring-2 focus:ring-red-500
                  "
                  aria-label="Delete task"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

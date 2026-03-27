'use client';

import { Task } from '@/lib/api';
import { Check, Pencil, Trash2 } from 'lucide-react';

/**
 * TaskCard Component - Luxury Edition
 *
 * Displays an individual task with premium styling.
 * Features:
 * - Refined card design with rounded-xl and soft shadows
 * - Smooth animations and transitions
 * - Professional iconography (Lucide React)
 * - Better hover states and color transitions
 */

interface TaskCardProps {
  task: Task;
  onToggle: (id: string) => void;
  onDelete: (id: string) => void;
  onEdit: (task: Task) => void;
}

export default function TaskCard({ task, onToggle, onDelete, onEdit }: TaskCardProps) {
  const { id, title, description, completed, created_at, updated_at } = task;

  // Format date to readable string
  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  const handleToggle = () => {
    onToggle(id);
  };

  const handleEdit = () => {
    onEdit(task);
  };

  const handleDelete = () => {
    onDelete(id);
  };

  return (
    <div
      className={`
        group bg-white rounded-xl shadow-sm border border-gray-200 
        hover:shadow-md hover:border-blue-300 
        transition-all duration-300 ease-in-out
        ${completed ? 'bg-green-50/50 border-green-200' : ''}
      `}
    >
      <div className="p-5">
        {/* Header: Checkbox and Title */}
        <div className="flex items-start gap-3 mb-3">
          {/* Toggle Checkbox with Animation */}
          <button
            onClick={handleToggle}
            type="button"
            role="checkbox"
            aria-checked={completed}
            aria-label={completed ? 'Mark as incomplete' : 'Mark as complete'}
            className={`
              flex-shrink-0 w-6 h-6 rounded-lg border-2 
              transition-all duration-300 ease-out
              focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
              flex items-center justify-center
              ${completed
                ? 'bg-gradient-to-br from-green-400 to-green-500 border-green-500 scale-105'
                : 'bg-white border-gray-300 hover:border-green-400 hover:scale-105'
              }
            `}
          >
            {completed && (
              <Check className="w-4 h-4 text-white animate-in zoom-in duration-200" />
            )}
          </button>

          {/* Task Title */}
          <h3
            className={`
              flex-1 text-lg font-semibold break-words
              transition-all duration-300
              ${completed
                ? 'text-gray-400 line-through'
                : 'text-gray-900'
              }
            `}
          >
            {title}
          </h3>
        </div>

        {/* Task Description (if exists) */}
        {description && description.trim() && (
          <p
            className={`
              ml-9 mb-4 text-sm leading-relaxed
              ${completed ? 'text-gray-400' : 'text-gray-600'}
            `}
          >
            {description}
          </p>
        )}

        {/* Footer: Date and Actions */}
        <div className="ml-9 flex items-center justify-between gap-3">
          {/* Dates */}
          <div className="flex flex-col gap-1">
            <time
              dateTime={created_at}
              className={`text-xs ${completed ? 'text-gray-400' : 'text-gray-500'}`}
            >
              Created {formatDate(created_at)}
            </time>
            {new Date(updated_at) > new Date(created_at) && (
              <time
                dateTime={updated_at}
                className={`text-xs ${completed ? 'text-gray-400' : 'text-gray-400'}`}
              >
                Updated {formatDate(updated_at)}
              </time>
            )}
          </div>

          {/* Action Buttons */}
          <div className="flex items-center gap-2">
            {/* Edit Button */}
            <button
              onClick={handleEdit}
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
              onClick={handleDelete}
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
  );
}

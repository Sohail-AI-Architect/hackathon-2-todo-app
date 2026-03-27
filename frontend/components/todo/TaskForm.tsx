'use client';

import { useState, FormEvent, useEffect } from 'react';
import { createTask, updateTask, Task, TaskCreate } from '@/lib/api';

/**
 * TaskForm Component
 *
 * Reusable form for creating and editing tasks.
 * Features:
 * - Title input (required, 1-200 chars)
 * - Description textarea (optional, 0-1000 chars)
 * - Form validation with error messages
 * - Loading state during submission
 * - Edit mode with pre-filled values
 * - Success callback to refresh task list
 */

interface TaskFormProps {
  onSuccess?: () => void;
  onCancel?: () => void;
  // Edit mode props
  editTask?: Task | null;
  onCloseEdit?: () => void;
}

export default function TaskForm({ onSuccess, onCancel, editTask, onCloseEdit }: TaskFormProps) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Validation constraints
  const TITLE_MIN_LENGTH = 1;
  const TITLE_MAX_LENGTH = 200;
  const DESCRIPTION_MAX_LENGTH = 1000;

  // Validation functions
  const validateTitle = (value: string): string | null => {
    if (!value.trim()) {
      return 'Title is required';
    }
    if (value.length < TITLE_MIN_LENGTH) {
      return 'Title must be at least 1 character';
    }
    if (value.length > TITLE_MAX_LENGTH) {
      return `Title must be less than ${TITLE_MAX_LENGTH} characters`;
    }
    return null;
  };

  const validateDescription = (value: string): string | null => {
    if (value.length > DESCRIPTION_MAX_LENGTH) {
      return `Description must be less than ${DESCRIPTION_MAX_LENGTH} characters`;
    }
    return null;
  };

  const [titleError, setTitleError] = useState<string | null>(null);
  const [descriptionError, setDescriptionError] = useState<string | null>(null);

  // Determine if we're in edit mode
  const isEditMode = !!editTask;

  // Pre-fill form when editTask changes
  useEffect(() => {
    if (editTask) {
      setTitle(editTask.title);
      setDescription(editTask.description || '');
    }
  }, [editTask]);

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);

    // Validate inputs
    const titleValidationError = validateTitle(title);
    const descriptionValidationError = validateDescription(description);

    setTitleError(titleValidationError);
    setDescriptionError(descriptionValidationError);

    if (titleValidationError || descriptionValidationError) {
      return;
    }

    setIsSubmitting(true);

    const taskData: TaskCreate = {
      title: title.trim(),
      description: description.trim() || undefined,
    };

    try {
      let response;
      
      if (isEditMode && editTask) {
        // Update existing task
        response = await updateTask(editTask.id, taskData);
      } else {
        // Create new task
        response = await createTask(taskData);
      }

      if (response.error) {
        setError(response.error || 'Failed to save task');
        return;
      }

      // Clear form on success
      setTitle('');
      setDescription('');
      setTitleError(null);
      setDescriptionError(null);

      // Trigger success callback to refresh list
      if (onSuccess) {
        onSuccess();
      }

      // Close edit mode if applicable
      if (onCloseEdit && isEditMode) {
        onCloseEdit();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An unexpected error occurred');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleTitleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    setTitle(newValue);
    // Clear error when user starts typing
    if (titleError) {
      setTitleError(null);
    }
  };

  const handleDescriptionChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newValue = e.target.value;
    setDescription(newValue);
    // Clear error when user starts typing
    if (descriptionError) {
      setDescriptionError(null);
    }
  };

  const handleCancel = () => {
    setTitle('');
    setDescription('');
    setTitleError(null);
    setDescriptionError(null);
    setError(null);
    if (onCloseEdit && isEditMode) {
      onCloseEdit();
    }
    if (onCancel) {
      onCancel();
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div className="bg-white rounded-lg shadow-md p-6 border border-gray-100">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">
          {isEditMode ? 'Edit Task' : 'Create New Task'}
        </h2>

        {/* Global Error Message */}
        {error && (
          <div
            className="mb-4 p-3 bg-red-50 border border-red-200 rounded-md text-red-700 text-sm"
            role="alert"
            aria-live="polite"
          >
            {error}
          </div>
        )}

        {/* Title Input */}
        <div className="mb-4">
          <label
            htmlFor="task-title"
            className="block text-sm font-medium text-gray-700 mb-2"
          >
            Title <span className="text-red-500" aria-label="required">*</span>
          </label>
          <input
            id="task-title"
            type="text"
            value={title}
            onChange={handleTitleChange}
            placeholder="Enter task title..."
            maxLength={TITLE_MAX_LENGTH}
            disabled={isSubmitting}
            aria-required="true"
            aria-invalid={!!titleError}
            aria-describedby={titleError ? 'title-error' : undefined}
            className={`
              w-full px-4 py-2.5 border rounded-md text-gray-900 placeholder-gray-400
              focus:outline-none focus:ring-2 focus:ring-offset-0 transition-colors
              disabled:bg-gray-100 disabled:cursor-not-allowed
              ${titleError
                ? 'border-red-300 focus:ring-red-500 focus:border-red-500'
                : 'border-gray-300 focus:ring-blue-500 focus:border-blue-500'
              }
            `}
          />
          {titleError && (
            <p id="title-error" className="mt-1.5 text-sm text-red-600" role="alert">
              {titleError}
            </p>
          )}
          <p className="mt-1 text-xs text-gray-500">
            {title.length}/{TITLE_MAX_LENGTH} characters
          </p>
        </div>

        {/* Description Textarea */}
        <div className="mb-6">
          <label
            htmlFor="task-description"
            className="block text-sm font-medium text-gray-700 mb-2"
          >
            Description <span className="text-gray-400">(optional)</span>
          </label>
          <textarea
            id="task-description"
            value={description}
            onChange={handleDescriptionChange}
            placeholder="Enter task description..."
            maxLength={DESCRIPTION_MAX_LENGTH}
            rows={4}
            disabled={isSubmitting}
            aria-invalid={!!descriptionError}
            aria-describedby={descriptionError ? 'description-error' : undefined}
            className={`
              w-full px-4 py-2.5 border rounded-md text-gray-900 placeholder-gray-400
              focus:outline-none focus:ring-2 focus:ring-offset-0 transition-colors resize-y
              disabled:bg-gray-100 disabled:cursor-not-allowed
              ${descriptionError
                ? 'border-red-300 focus:ring-red-500 focus:border-red-500'
                : 'border-gray-300 focus:ring-blue-500 focus:border-blue-500'
              }
            `}
          />
          {descriptionError && (
            <p id="description-error" className="mt-1.5 text-sm text-red-600" role="alert">
              {descriptionError}
            </p>
          )}
          <p className="mt-1 text-xs text-gray-500">
            {description.length}/{DESCRIPTION_MAX_LENGTH} characters
          </p>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-3">
          <button
            type="submit"
            disabled={isSubmitting}
            aria-busy={isSubmitting}
            className={`
              flex-1 sm:flex-none px-6 py-2.5 rounded-md font-medium text-white
              focus:outline-none focus:ring-2 focus:ring-offset-2 transition-all
              disabled:opacity-50 disabled:cursor-not-allowed
              ${isSubmitting
                ? 'bg-blue-400 cursor-not-allowed'
                : 'bg-blue-600 hover:bg-blue-700 focus:ring-blue-500'
              }
            `}
          >
            {isSubmitting ? (
              <span className="flex items-center justify-center gap-2">
                <svg
                  className="animate-spin h-5 w-5"
                  xmlns="http://www.w3.org/2000/svg"
                  fill="none"
                  viewBox="0 0 24 24"
                  aria-hidden="true"
                >
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                {isEditMode ? 'Updating...' : 'Creating...'}
              </span>
            ) : (
              isEditMode ? 'Update Task' : 'Add Task'
            )}
          </button>

          {(onCancel || (onCloseEdit && isEditMode)) && (
            <button
              type="button"
              onClick={handleCancel}
              disabled={isSubmitting}
              className="px-6 py-2.5 border border-gray-300 rounded-md font-medium text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Cancel
            </button>
          )}
        </div>
      </div>
    </form>
  );
}

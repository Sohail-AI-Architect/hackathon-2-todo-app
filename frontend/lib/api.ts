import { signOut, getCurrentUser } from './auth';

/**
 * API Client for Todo App Backend
 *
 * All API calls automatically include JWT authentication token
 * from the current Better Auth session. Invalid/expired tokens
 * trigger automatic sign-out and redirect to login.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'https://iqra-sohail-2025-hackathon-2-backend.hf.space';

/**
 * Task Types
 */
export interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string;
  completed: boolean;
  created_at: string;
  updated_at: string;
}

export interface TaskCreate {
  title: string;
  description?: string;
}

export interface TaskUpdate {
  title?: string;
  description?: string;
  completed?: boolean;
}

/**
 * API Response Types
 */
interface ApiResponse<T> {
  data?: T;
  error?: string;
  status: number;
}

/**
 * Fetch wrapper with automatic JWT token attachment
 *
 * - Gets token from current session in localStorage
 * - Adds Authorization: Bearer <token> header
 * - Handles 401 Unauthorized by redirecting to login
 * - Returns typed response data
 */
async function fetchWithAuth<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<ApiResponse<T>> {
  try {
    // Get JWT token from localStorage (stored by auth provider)
    let token: string | null = null;
    
    if (typeof window !== 'undefined') {
      const storedSession = localStorage.getItem('session');
      if (storedSession) {
        try {
          const session = JSON.parse(storedSession);
          token = session.token;
        } catch (e) {
          console.error('Failed to parse session:', e);
        }
      }
    }

    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string> || {}),
    };

    // Attach JWT token if available
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    // Handle 401 Unauthorized - token expired or invalid
    if (response.status === 401) {
      console.warn('Unauthorized access - redirecting to login');
      if (typeof window !== 'undefined') {
        localStorage.removeItem('session');
        window.location.href = '/login';
      }
      return { error: 'Unauthorized', status: 401 };
    }

    // Handle 204 No Content (DELETE, some updates)
    if (response.status === 204) {
      return { data: null as T, status: 204 };
    }

    // Parse response body safely
    let data = null;
    if (response.ok) {
      const text = await response.text();
      data = text ? JSON.parse(text) : null;
    }

    if (!response.ok) {
      return {
        error: data?.message || 'An error occurred',
        status: response.status,
      };
    }

    return { data: data as T, status: response.status };
  } catch (error) {
    console.error('API fetch error:', error);
    return {
      error: error instanceof Error ? error.message : 'Network error',
      status: 0,
    };
  }
}

/**
 * Task API Methods
 */

/**
 * Fetch all tasks for current user
 * GET /tasks
 */
export async function getTasks(): Promise<ApiResponse<Task[]>> {
  return fetchWithAuth<Task[]>('/tasks', {
    method: 'GET',
  });
}

/**
 * Create a new task
 * POST /tasks
 */
export async function createTask(task: TaskCreate): Promise<ApiResponse<Task>> {
  return fetchWithAuth<Task>('/tasks', {
    method: 'POST',
    body: JSON.stringify(task),
  });
}

/**
 * Update an existing task
 * PUT /tasks/{id}
 */
export async function updateTask(id: string, task: TaskUpdate): Promise<ApiResponse<Task>> {
  return fetchWithAuth<Task>(`/tasks/${id}`, {
    method: 'PUT',
    body: JSON.stringify(task),
  });
}

/**
 * Delete a task
 * DELETE /tasks/{id}
 */
export async function deleteTask(id: string): Promise<ApiResponse<void>> {
  return fetchWithAuth<void>(`/tasks/${id}`, {
    method: 'DELETE',
  });
}

/**
 * Toggle task completion status
 * PATCH /tasks/{id}/complete
 */
export async function toggleComplete(id: string): Promise<ApiResponse<Task>> {
  return fetchWithAuth<Task>(`/tasks/${id}/complete`, {
    method: 'PATCH',
  });
}

/**
 * Get a single task by ID
 * GET /tasks/{id}
 */
export async function getTask(id: string): Promise<ApiResponse<Task>> {
  return fetchWithAuth<Task>(`/tasks/${id}`, {
    method: 'GET',
  });
}

export default {
  getTasks,
  createTask,
  updateTask,
  deleteTask,
  toggleComplete,
  getTask,
};

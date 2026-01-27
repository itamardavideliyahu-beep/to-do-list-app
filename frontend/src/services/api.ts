import axios from 'axios';
import type { Task, CreateTaskRequest, UpdateTaskRequest, TaskStats } from '../types/Task';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const taskAPI = {
  // Get all tasks
  getTasks: async (params?: { completed?: boolean; priority?: string }): Promise<{ tasks: Task[]; total: number }> => {
    const queryParams = new URLSearchParams();
    if (params?.completed !== undefined) queryParams.append('completed', String(params.completed));
    if (params?.priority) queryParams.append('priority', params.priority);
    
    const response = await api.get(`/api/tasks?${queryParams}`);
    return response.data;
  },

  // Get single task
  getTask: async (id: number): Promise<Task> => {
    const response = await api.get(`/api/tasks/${id}`);
    return response.data;
  },

  // Create task
  createTask: async (task: CreateTaskRequest): Promise<Task> => {
    const response = await api.post('/api/tasks', task);
    return response.data;
  },

  // Update task
  updateTask: async (id: number, task: UpdateTaskRequest): Promise<Task> => {
    const response = await api.put(`/api/tasks/${id}`, task);
    return response.data;
  },

  // Delete task
  deleteTask: async (id: number): Promise<void> => {
    await api.delete(`/api/tasks/${id}`);
  },

  // Get statistics
  getStats: async (): Promise<TaskStats> => {
    const response = await api.get('/api/stats');
    return response.data;
  },

  // Health check
  healthCheck: async (): Promise<{ status: string; version: string }> => {
    const response = await api.get('/health');
    return response.data;
  },
};

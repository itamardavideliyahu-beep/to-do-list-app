/**
 * handlers.ts - MSW Request Handlers
 * 
 * 🎯 Purpose: Mock API responses for testing
 * - Define mock responses for all API endpoints
 * - Simulate success and error scenarios
 */

import { http, HttpResponse } from 'msw';
import type { Task, TaskStats } from '../../types/Task';

const API_URL = 'http://localhost:8000';

// Mock data
export const mockTasks: Task[] = [
  {
    id: 1,
    title: 'Test Task 1',
    description: 'Test description 1',
    completed: false,
    priority: 'high',
    created_at: '2026-01-27T10:00:00Z',
    updated_at: '2026-01-27T10:00:00Z',
  },
  {
    id: 2,
    title: 'Test Task 2',
    description: 'Test description 2',
    completed: true,
    priority: 'medium',
    created_at: '2026-01-27T09:00:00Z',
    updated_at: '2026-01-27T09:00:00Z',
  },
  {
    id: 3,
    title: 'Test Task 3',
    description: 'Test description 3',
    completed: false,
    priority: 'low',
    created_at: '2026-01-27T08:00:00Z',
    updated_at: '2026-01-27T08:00:00Z',
  },
];

export const mockStats: TaskStats = {
  total: 3,
  completed: 1,
  pending: 2,
  by_priority: {
    high: 1,
    medium: 1,
    low: 1,
  },
};

export const handlers = [
  // Health check
  http.get(`${API_URL}/health`, () => {
    return HttpResponse.json({
      status: 'healthy',
      timestamp: new Date().toISOString(),
      version: '1.0.0',
    });
  }),

  // Get all tasks
  http.get(`${API_URL}/api/tasks`, () => {
    return HttpResponse.json({
      tasks: mockTasks,
      total: mockTasks.length,
    });
  }),

  // Get task by ID
  http.get(`${API_URL}/api/tasks/:id`, ({ params }) => {
    const { id } = params;
    const task = mockTasks.find((t) => t.id === Number(id));
    
    if (!task) {
      return new HttpResponse(null, {
        status: 404,
        statusText: 'Not Found',
      });
    }
    
    return HttpResponse.json(task);
  }),

  // Create task
  http.post(`${API_URL}/api/tasks`, async ({ request }) => {
    const newTask = await request.json() as Partial<Task>;
    const task: Task = {
      id: mockTasks.length + 1,
      title: newTask.title || 'New Task',
      description: newTask.description || '',
      completed: false,
      priority: newTask.priority || 'medium',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    
    return HttpResponse.json(task, { status: 201 });
  }),

  // Update task
  http.put(`${API_URL}/api/tasks/:id`, async ({ params, request }) => {
    const { id } = params;
    const updates = await request.json() as Partial<Task>;
    const task = mockTasks.find((t) => t.id === Number(id));
    
    if (!task) {
      return new HttpResponse(null, {
        status: 404,
        statusText: 'Not Found',
      });
    }
    
    const updatedTask = {
      ...task,
      ...updates,
      updated_at: new Date().toISOString(),
    };
    
    return HttpResponse.json(updatedTask);
  }),

  // Delete task
  http.delete(`${API_URL}/api/tasks/:id`, ({ params }) => {
    const { id } = params;
    const task = mockTasks.find((t) => t.id === Number(id));
    
    if (!task) {
      return new HttpResponse(null, {
        status: 404,
        statusText: 'Not Found',
      });
    }
    
    return new HttpResponse(null, { status: 204 });
  }),

  // Get statistics
  http.get(`${API_URL}/api/stats`, () => {
    return HttpResponse.json(mockStats);
  }),
];

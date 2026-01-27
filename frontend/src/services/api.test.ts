/**
 * api.test.ts - API Service Tests
 * 
 * 🎯 Testing: API client functions with MSW mocking
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { taskAPI } from './api';
import { server } from '../test/mocks/server';
import { http, HttpResponse } from 'msw';
import type { Task } from '../types/Task';

const API_URL = 'http://localhost:8000';

describe('taskAPI', () => {
  describe('getTasks', () => {
    it('fetches all tasks successfully', async () => {
      const result = await taskAPI.getTasks();
      
      expect(result).toHaveProperty('tasks');
      expect(result).toHaveProperty('total');
      expect(Array.isArray(result.tasks)).toBe(true);
      expect(result.tasks.length).toBeGreaterThan(0);
    });

    it('includes query parameters', async () => {
      let requestUrl = '';
      
      server.use(
        http.get(`${API_URL}/api/tasks`, ({ request }) => {
          requestUrl = request.url;
          return HttpResponse.json({ tasks: [], total: 0 });
        })
      );
      
      await taskAPI.getTasks({ completed: true, priority: 'high' });
      
      expect(requestUrl).toContain('completed=true');
      expect(requestUrl).toContain('priority=high');
    });

    it('handles empty task list', async () => {
      server.use(
        http.get(`${API_URL}/api/tasks`, () => {
          return HttpResponse.json({ tasks: [], total: 0 });
        })
      );
      
      const result = await taskAPI.getTasks();
      
      expect(result.tasks).toEqual([]);
      expect(result.total).toBe(0);
    });

    it('handles network errors', async () => {
      server.use(
        http.get(`${API_URL}/api/tasks`, () => {
          return HttpResponse.error();
        })
      );
      
      await expect(taskAPI.getTasks()).rejects.toThrow();
    });
  });

  describe('getTask', () => {
    it('fetches a single task by ID', async () => {
      const task = await taskAPI.getTask(1);
      
      expect(task).toHaveProperty('id', 1);
      expect(task).toHaveProperty('title');
      expect(task).toHaveProperty('completed');
    });

    it('throws error for non-existent task', async () => {
      await expect(taskAPI.getTask(99999)).rejects.toThrow();
    });
  });

  describe('createTask', () => {
    it('creates a new task', async () => {
      const newTaskData = {
        title: 'New Test Task',
        description: 'Description',
        priority: 'high' as const,
      };
      
      const task = await taskAPI.createTask(newTaskData);
      
      expect(task).toHaveProperty('id');
      expect(task.title).toBe('New Test Task');
      expect(task.description).toBe('Description');
      expect(task.priority).toBe('high');
      expect(task.completed).toBe(false);
    });

    it('creates task with minimal data', async () => {
      const task = await taskAPI.createTask({ title: 'Minimal' });
      
      expect(task.title).toBe('Minimal');
      expect(task).toHaveProperty('id');
    });

    it('handles validation errors', async () => {
      server.use(
        http.post(`${API_URL}/api/tasks`, () => {
          return new HttpResponse(null, {
            status: 422,
            statusText: 'Validation Error',
          });
        })
      );
      
      await expect(
        taskAPI.createTask({ title: '' })
      ).rejects.toThrow();
    });
  });

  describe('updateTask', () => {
    it('updates an existing task', async () => {
      const updates = {
        title: 'Updated Title',
        completed: true,
      };
      
      const task = await taskAPI.updateTask(1, updates);
      
      expect(task.title).toBe('Updated Title');
      expect(task.completed).toBe(true);
    });

    it('partially updates a task', async () => {
      const task = await taskAPI.updateTask(1, { completed: true });
      
      expect(task.completed).toBe(true);
    });

    it('throws error for non-existent task', async () => {
      await expect(
        taskAPI.updateTask(99999, { title: 'Updated' })
      ).rejects.toThrow();
    });
  });

  describe('deleteTask', () => {
    it('deletes a task successfully', async () => {
      await expect(taskAPI.deleteTask(1)).resolves.not.toThrow();
    });

    it('throws error for non-existent task', async () => {
      await expect(taskAPI.deleteTask(99999)).rejects.toThrow();
    });
  });

  describe('getStats', () => {
    it('fetches statistics', async () => {
      const stats = await taskAPI.getStats();
      
      expect(stats).toHaveProperty('total');
      expect(stats).toHaveProperty('completed');
      expect(stats).toHaveProperty('pending');
      expect(stats).toHaveProperty('by_priority');
    });

    it('returns correct stat structure', async () => {
      const stats = await taskAPI.getStats();
      
      expect(typeof stats.total).toBe('number');
      expect(typeof stats.completed).toBe('number');
      expect(typeof stats.pending).toBe('number');
      expect(typeof stats.by_priority).toBe('object');
    });
  });

  describe('healthCheck', () => {
    it('checks API health', async () => {
      const health = await taskAPI.healthCheck();
      
      expect(health).toHaveProperty('status', 'healthy');
      expect(health).toHaveProperty('timestamp');
      expect(health).toHaveProperty('version');
    });

    it('handles unhealthy API', async () => {
      server.use(
        http.get(`${API_URL}/health`, () => {
          return HttpResponse.json({ status: 'unhealthy' });
        })
      );
      
      const health = await taskAPI.healthCheck();
      expect(health.status).toBe('unhealthy');
    });
  });

  describe('Error Handling', () => {
    it('handles 500 server errors', async () => {
      server.use(
        http.get(`${API_URL}/api/tasks`, () => {
          return new HttpResponse(null, {
            status: 500,
            statusText: 'Internal Server Error',
          });
        })
      );
      
      await expect(taskAPI.getTasks()).rejects.toThrow();
    });

    it('handles network timeouts', async () => {
      server.use(
        http.get(`${API_URL}/api/tasks`, async () => {
          await new Promise(resolve => setTimeout(resolve, 100));
          return HttpResponse.error();
        })
      );
      
      await expect(taskAPI.getTasks()).rejects.toThrow();
    });

    it('handles malformed JSON responses', async () => {
      server.use(
        http.get(`${API_URL}/api/tasks`, () => {
          return new HttpResponse('Invalid JSON{{{', {
            status: 500,
            headers: { 'Content-Type': 'application/json' },
          });
        })
      );
      
      // Axios will either throw an error or return undefined for malformed JSON
      try {
        const result = await taskAPI.getTasks();
        // If it doesn't throw, result should be undefined or have undefined tasks
        expect(result === undefined || result.tasks === undefined).toBe(true);
      } catch (error) {
        // If it throws, that's also acceptable behavior
        expect(error).toBeDefined();
      }
    });
  });

  describe('Request Configuration', () => {
    it('sets correct content-type header', async () => {
      let headers: Headers | undefined;
      
      server.use(
        http.post(`${API_URL}/api/tasks`, ({ request }) => {
          headers = request.headers;
          return HttpResponse.json({ id: 1, title: 'Test', completed: false, priority: 'medium', created_at: '', updated_at: '' });
        })
      );
      
      await taskAPI.createTask({ title: 'Test' });
      
      expect(headers?.get('Content-Type')).toContain('application/json');
    });

    it('uses correct base URL', async () => {
      let requestUrl = '';
      
      server.use(
        http.get(`${API_URL}/api/tasks`, ({ request }) => {
          requestUrl = request.url;
          return HttpResponse.json({ tasks: [], total: 0 });
        })
      );
      
      await taskAPI.getTasks();
      
      expect(requestUrl).toContain(API_URL);
    });
  });
});

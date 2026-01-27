/**
 * TaskList.test.tsx - Component Tests
 * 
 * 🎯 Testing: Task list with filtering
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { TaskList } from './TaskList';
import type { Task } from '../types/Task';

const mockTasks: Task[] = [
  {
    id: 1,
    title: 'Completed Task',
    description: 'This is done',
    completed: true,
    priority: 'high',
    created_at: '2026-01-27T10:00:00Z',
    updated_at: '2026-01-27T10:00:00Z',
  },
  {
    id: 2,
    title: 'Active Task 1',
    description: 'Not done yet',
    completed: false,
    priority: 'medium',
    created_at: '2026-01-27T09:00:00Z',
    updated_at: '2026-01-27T09:00:00Z',
  },
  {
    id: 3,
    title: 'Active Task 2',
    description: 'Also not done',
    completed: false,
    priority: 'low',
    created_at: '2026-01-27T08:00:00Z',
    updated_at: '2026-01-27T08:00:00Z',
  },
];

describe('TaskList', () => {
  it('renders all tasks by default', () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="all"
        onFilterChange={mockFilterChange}
      />
    );
    
    expect(screen.getByText('Completed Task')).toBeInTheDocument();
    expect(screen.getByText('Active Task 1')).toBeInTheDocument();
    expect(screen.getByText('Active Task 2')).toBeInTheDocument();
  });

  it('shows filter buttons', () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="all"
        onFilterChange={mockFilterChange}
      />
    );
    
    expect(screen.getByRole('button', { name: /all/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /active/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /completed/i })).toBeInTheDocument();
  });

  it('filters to show only active tasks', async () => {
    const user = userEvent.setup();
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="active"
        onFilterChange={mockFilterChange}
      />
    );
    
    // Should show only active tasks
    expect(screen.getByText('Active Task 1')).toBeInTheDocument();
    expect(screen.getByText('Active Task 2')).toBeInTheDocument();
    expect(screen.queryByText('Completed Task')).not.toBeInTheDocument();
  });

  it('filters to show only completed tasks', async () => {
    const user = userEvent.setup();
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="completed"
        onFilterChange={mockFilterChange}
      />
    );
    
    // Should show only completed tasks
    expect(screen.getByText('Completed Task')).toBeInTheDocument();
    expect(screen.queryByText('Active Task 1')).not.toBeInTheDocument();
    expect(screen.queryByText('Active Task 2')).not.toBeInTheDocument();
  });

  it('calls onFilterChange when filter button clicked', async () => {
    const user = userEvent.setup();
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="all"
        onFilterChange={mockFilterChange}
      />
    );
    
    // Click active filter
    await user.click(screen.getByRole('button', { name: /^active \(/i }));
    
    expect(mockFilterChange).toHaveBeenCalledWith('active');
  });

  it('shows empty state when no tasks', () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={[]}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="all"
        onFilterChange={mockFilterChange}
      />
    );
    
    expect(screen.getByText(/no tasks/i)).toBeInTheDocument();
    expect(screen.getByText(/get started by creating/i)).toBeInTheDocument();
  });

  it('shows empty state when filter has no matches', async () => {
    const allCompletedTasks = mockTasks.map(t => ({ ...t, completed: true }));
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={allCompletedTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="active"
        onFilterChange={mockFilterChange}
      />
    );
    
    expect(screen.getByText(/no tasks/i)).toBeInTheDocument();
    expect(screen.getByText(/no active tasks/i)).toBeInTheDocument();
  });

  it('highlights active filter button', async () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="active"
        onFilterChange={mockFilterChange}
      />
    );
    
    const activeButton = screen.getByRole('button', { name: /^active \(/i });
    
    // Button should have active styling (blue background and white text)
    expect(activeButton.className).toContain('bg-blue-600');
    expect(activeButton.className).toContain('text-white');
  });

  it('passes correct handlers to TaskItem components', async () => {
    const user = userEvent.setup();
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    const mockFilterChange = vi.fn();
    
    render(
      <TaskList
        tasks={mockTasks}
        onToggle={mockToggle}
        onDelete={mockDelete}
        filter="all"
        onFilterChange={mockFilterChange}
      />
    );
    
    // Click first checkbox
    const checkboxes = screen.getAllByRole('checkbox');
    await user.click(checkboxes[0]);
    
    expect(mockToggle).toHaveBeenCalled();
    
    // Wait for delete buttons to be rendered, then click first one
    await waitFor(() => {
      const deleteButtons = screen.getAllByTitle(/delete/i);
      expect(deleteButtons.length).toBeGreaterThan(0);
    });
    
    const deleteButtons = screen.getAllByTitle(/delete/i);
    await user.click(deleteButtons[0]);
    
    await waitFor(() => {
      expect(mockDelete).toHaveBeenCalled();
    });
  });
});

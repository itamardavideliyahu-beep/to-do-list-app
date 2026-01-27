/**
 * TaskItem.test.tsx - Component Tests
 * 
 * 🎯 Testing: Individual task item component
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { TaskItem } from './TaskItem';
import type { Task } from '../types/Task';

const mockTask: Task = {
  id: 1,
  title: 'Test Task',
  description: 'Test Description',
  completed: false,
  priority: 'medium',
  created_at: '2026-01-27T10:00:00Z',
  updated_at: '2026-01-27T10:00:00Z',
};

describe('TaskItem', () => {
  it('renders task information', () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={mockTask}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    expect(screen.getByText('Test Task')).toBeInTheDocument();
    expect(screen.getByText('Test Description')).toBeInTheDocument();
    expect(screen.getByText(/medium/i)).toBeInTheDocument();
  });

  it('shows checkbox as unchecked when task is not completed', () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={mockTask}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    const checkbox = screen.getByRole('checkbox');
    expect(checkbox).not.toBeChecked();
  });

  it('shows checkbox as checked when task is completed', () => {
    const completedTask = { ...mockTask, completed: true };
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={completedTask}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    const checkbox = screen.getByRole('checkbox');
    expect(checkbox).toBeChecked();
  });

  it('calls onToggle when checkbox is clicked', async () => {
    const user = userEvent.setup();
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={mockTask}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    await user.click(screen.getByRole('checkbox'));
    
    expect(mockToggle).toHaveBeenCalledWith(mockTask.id);
  });

  it('calls onDelete when delete button is clicked', async () => {
    const user = userEvent.setup();
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={mockTask}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    // Find button by title attribute
    await user.click(screen.getByTitle(/delete/i));
    
    expect(mockDelete).toHaveBeenCalledWith(mockTask.id);
  });

  it('displays different priority badges', () => {
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    // High priority
    const highTask = { ...mockTask, priority: 'high' as const };
    const { rerender } = render(
      <TaskItem task={highTask} onToggle={mockToggle} onDelete={mockDelete} />
    );
    expect(screen.getByText(/high/i)).toBeInTheDocument();
    
    // Medium priority
    const mediumTask = { ...mockTask, priority: 'medium' as const };
    rerender(
      <TaskItem task={mediumTask} onToggle={mockToggle} onDelete={mockDelete} />
    );
    expect(screen.getByText(/medium/i)).toBeInTheDocument();
    
    // Low priority
    const lowTask = { ...mockTask, priority: 'low' as const };
    rerender(
      <TaskItem task={lowTask} onToggle={mockToggle} onDelete={mockDelete} />
    );
    expect(screen.getByText(/low/i)).toBeInTheDocument();
  });

  it('applies completed styling when task is done', () => {
    const completedTask = { ...mockTask, completed: true };
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={completedTask}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    const title = screen.getByText('Test Task');
    expect(title).toHaveClass('line-through');
  });

  it('shows task without description', () => {
    const taskWithoutDesc = { ...mockTask, description: '' };
    const mockToggle = vi.fn();
    const mockDelete = vi.fn();
    
    render(
      <TaskItem
        task={taskWithoutDesc}
        onToggle={mockToggle}
        onDelete={mockDelete}
      />
    );
    
    expect(screen.getByText('Test Task')).toBeInTheDocument();
    expect(screen.queryByText('Test Description')).not.toBeInTheDocument();
  });
});

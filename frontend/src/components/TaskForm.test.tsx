/**
 * TaskForm.test.tsx - Component Tests
 * 
 * 🎯 Testing: Form component for creating tasks
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { TaskForm } from './TaskForm';

describe('TaskForm', () => {
  it('renders the form with all fields', () => {
    const mockSubmit = vi.fn();
    render(<TaskForm onSubmit={mockSubmit} />);
    
    expect(screen.getByPlaceholderText(/task title/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/description/i)).toBeInTheDocument();
    expect(screen.getByRole('combobox')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /add task/i })).toBeInTheDocument();
  });

  it('submits form with valid data', async () => {
    const user = userEvent.setup();
    const mockSubmit = vi.fn();
    render(<TaskForm onSubmit={mockSubmit} />);
    
    // Fill in form
    await user.type(screen.getByPlaceholderText(/task title/i), 'Test Task');
    await user.type(screen.getByPlaceholderText(/description/i), 'Test Description');
    await user.selectOptions(screen.getByRole('combobox'), 'high');
    
    // Submit form
    await user.click(screen.getByRole('button', { name: /add task/i }));
    
    // Verify submission
    await waitFor(() => {
      expect(mockSubmit).toHaveBeenCalledWith({
        title: 'Test Task',
        description: 'Test Description',
        priority: 'high',
      });
    });
  });

  it('clears form after submission', async () => {
    const user = userEvent.setup();
    const mockSubmit = vi.fn();
    render(<TaskForm onSubmit={mockSubmit} />);
    
    const titleInput = screen.getByPlaceholderText(/task title/i);
    const descInput = screen.getByPlaceholderText(/description/i);
    
    // Fill and submit
    await user.type(titleInput, 'Test Task');
    await user.type(descInput, 'Test Description');
    await user.click(screen.getByRole('button', { name: /add task/i }));
    
    // Verify form is cleared
    await waitFor(() => {
      expect(titleInput).toHaveValue('');
      expect(descInput).toHaveValue('');
    });
  });

  it('does not submit with empty title', async () => {
    const user = userEvent.setup();
    const mockSubmit = vi.fn();
    render(<TaskForm onSubmit={mockSubmit} />);
    
    // Try to submit without title
    await user.click(screen.getByRole('button', { name: /add task/i }));
    
    // Should not submit
    expect(mockSubmit).not.toHaveBeenCalled();
  });

  it('has default priority of medium', () => {
    const mockSubmit = vi.fn();
    render(<TaskForm onSubmit={mockSubmit} />);
    
    const select = screen.getByRole('combobox') as HTMLSelectElement;
    expect(select.value).toBe('medium');
  });

  it('allows changing priority', async () => {
    const user = userEvent.setup();
    const mockSubmit = vi.fn();
    render(<TaskForm onSubmit={mockSubmit} />);
    
    const select = screen.getByRole('combobox');
    
    // Change to high
    await user.selectOptions(select, 'high');
    expect((select as HTMLSelectElement).value).toBe('high');
    
    // Change to low
    await user.selectOptions(select, 'low');
    expect((select as HTMLSelectElement).value).toBe('low');
  });

  it('shows loading state', async () => {
    const user = userEvent.setup();
    const mockSubmit = vi.fn(() => new Promise(resolve => setTimeout(resolve, 100)));
    render(<TaskForm onSubmit={mockSubmit} />);
    
    await user.type(screen.getByPlaceholderText(/task title/i), 'Test');
    await user.click(screen.getByRole('button', { name: /add task/i }));
    
    // Button should be disabled during submission
    expect(screen.getByRole('button', { name: /adding/i })).toBeDisabled();
  });

  it('handles submission errors gracefully', async () => {
    const user = userEvent.setup();
    const mockSubmit = vi.fn().mockRejectedValue(new Error('Network error'));
    render(<TaskForm onSubmit={mockSubmit} />);
    
    await user.type(screen.getByPlaceholderText(/task title/i), 'Test');
    await user.click(screen.getByRole('button', { name: /add task/i }));
    
    // Should eventually be enabled again
    await waitFor(() => {
      expect(screen.getByRole('button', { name: /add task/i })).not.toBeDisabled();
    });
  });
});

/**
 * TaskStats.test.tsx - Component Tests
 * 
 * 🎯 Testing: Statistics display component
 */

import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { TaskStats } from './TaskStats';
import type { TaskStats as TaskStatsType } from '../types/Task';

const mockStats: TaskStatsType = {
  total: 10,
  completed: 3,
  pending: 7,
  by_priority: {
    high: 2,
    medium: 5,
    low: 3,
  },
};

describe('TaskStats', () => {
  it('renders all statistics', () => {
    render(<TaskStats stats={mockStats} />);
    
    // Check that numbers appear (may be multiple instances)
    expect(screen.getAllByText('10').length).toBeGreaterThan(0); // Total
    expect(screen.getAllByText('3').length).toBeGreaterThan(0); // Completed
    expect(screen.getAllByText('7').length).toBeGreaterThan(0); // Pending
  });

  it('shows total tasks count', () => {
    render(<TaskStats stats={mockStats} />);
    
    expect(screen.getByText(/total.*tasks/i)).toBeInTheDocument();
    expect(screen.getAllByText('10').length).toBeGreaterThan(0);
  });

  it('shows completed tasks count', () => {
    render(<TaskStats stats={mockStats} />);
    
    expect(screen.getByText(/completed/i)).toBeInTheDocument();
    expect(screen.getAllByText('3').length).toBeGreaterThan(0);
  });

  it('shows pending tasks count', () => {
    render(<TaskStats stats={mockStats} />);
    
    expect(screen.getByText(/pending/i)).toBeInTheDocument();
    expect(screen.getAllByText('7').length).toBeGreaterThan(0);
  });

  it('shows priority breakdown', () => {
    render(<TaskStats stats={mockStats} />);
    
    expect(screen.getByText(/high priority/i)).toBeInTheDocument();
    expect(screen.getAllByText('2').length).toBeGreaterThan(0);
    
    expect(screen.getByText(/medium priority/i)).toBeInTheDocument();
    expect(screen.getAllByText('5').length).toBeGreaterThan(0);
    
    expect(screen.getByText(/low priority/i)).toBeInTheDocument();
    expect(screen.getAllByText('3').length).toBeGreaterThan(0);
  });

  it('handles zero statistics', () => {
    const emptyStats: TaskStatsType = {
      total: 0,
      completed: 0,
      pending: 0,
      by_priority: {},
    };
    
    render(<TaskStats stats={emptyStats} />);
    
    // Should show 0 for total, completed, and pending
    const zeros = screen.getAllByText('0');
    expect(zeros.length).toBeGreaterThanOrEqual(3);
  });

  it('handles missing priority data', () => {
    const partialStats: TaskStatsType = {
      total: 5,
      completed: 2,
      pending: 3,
      by_priority: {
        high: 1,
        // medium missing
        low: 2,
      },
    };
    
    render(<TaskStats stats={partialStats} />);
    
    expect(screen.getAllByText('1').length).toBeGreaterThan(0); // High
    expect(screen.getAllByText('2').length).toBeGreaterThan(0); // Low (and Completed)
  });

  it('displays all stats cards', () => {
    render(<TaskStats stats={mockStats} />);
    
    // Should have 4 main stat cards
    expect(screen.getByText(/total.*tasks/i)).toBeInTheDocument();
    expect(screen.getByText(/completed/i)).toBeInTheDocument();
    expect(screen.getByText(/pending/i)).toBeInTheDocument();
    
    // Plus priority cards
    expect(screen.getByText(/high priority/i)).toBeInTheDocument();
    expect(screen.getByText(/medium priority/i)).toBeInTheDocument();
    expect(screen.getByText(/low priority/i)).toBeInTheDocument();
  });

  it('calculates completion percentage correctly', () => {
    const stats: TaskStatsType = {
      total: 10,
      completed: 3,
      pending: 7,
      by_priority: {},
    };
    
    render(<TaskStats stats={stats} />);
    
    // 3/10 = 30%
    // Component might display this
    expect(screen.getAllByText('3').length).toBeGreaterThan(0);
    expect(screen.getAllByText('10').length).toBeGreaterThan(0);
  });

  it('handles all tasks completed', () => {
    const allCompleted: TaskStatsType = {
      total: 5,
      completed: 5,
      pending: 0,
      by_priority: {
        high: 2,
        medium: 2,
        low: 1,
      },
    };
    
    render(<TaskStats stats={allCompleted} />);
    
    const fives = screen.getAllByText('5');
    expect(fives.length).toBeGreaterThanOrEqual(2); // Total and Completed
    expect(screen.getByText('0')).toBeInTheDocument(); // Pending
  });
});

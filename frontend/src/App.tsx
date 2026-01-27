import { useState, useEffect } from 'react';
import type { Task, CreateTaskRequest, TaskStats as TaskStatsType } from './types/Task';
import { taskAPI } from './services/api';
import { TaskForm } from './components/TaskForm';
import { TaskList } from './components/TaskList';
import { TaskStats } from './components/TaskStats';
import { DarkModeToggle } from './components/DarkModeToggle';
import { Toaster, toast } from 'react-hot-toast';
import { motion } from 'framer-motion';

function App() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [stats, setStats] = useState<TaskStatsType>({
    total: 0,
    completed: 0,
    pending: 0,
    by_priority: {},
  });
  const [filter, setFilter] = useState<'all' | 'active' | 'completed'>('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDarkMode, setIsDarkMode] = useState(() => {
    // Load dark mode preference from localStorage
    const saved = localStorage.getItem('darkMode');
    return saved ? JSON.parse(saved) : false;
  });

  // Load tasks and stats
  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [tasksResponse, statsData] = await Promise.all([
        taskAPI.getTasks(),
        taskAPI.getStats(),
      ]);
      setTasks(tasksResponse.tasks);
      setStats(statsData);
    } catch (err) {
      setError('Failed to load tasks. Make sure the backend is running.');
      console.error('Error loading data:', err);
      toast.error('Failed to load tasks');
    } finally {
      setLoading(false);
    }
  };

  // Update only stats (without reloading tasks)
  const updateStats = async () => {
    try {
      const statsData = await taskAPI.getStats();
      setStats(statsData);
    } catch (err) {
      console.error('Error updating stats:', err);
    }
  };

  // Toggle dark mode
  const toggleDarkMode = () => {
    setIsDarkMode((prev: boolean) => {
      const newValue = !prev;
      localStorage.setItem('darkMode', JSON.stringify(newValue));
      return newValue;
    });
  };

  // Apply dark mode class to document
  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDarkMode]);

  useEffect(() => {
    loadData();
  }, []);

  // Create task with optimistic update
  const handleCreateTask = async (task: CreateTaskRequest) => {
    // Create temporary task with negative ID
    const tempTask: Task = {
      id: -Date.now(),
      title: task.title,
      description: task.description || '',
      priority: task.priority || 'medium',
      completed: false,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    // Optimistic update - add to UI immediately
    setTasks([tempTask, ...tasks]);
    
    // Optimistic stats update
    setStats(prev => ({
      ...prev,
      total: prev.total + 1,
      pending: prev.pending + 1,
      by_priority: {
        ...prev.by_priority,
        [tempTask.priority]: (prev.by_priority[tempTask.priority] || 0) + 1,
      },
    }));

    const toastId = toast.loading('Creating task...');

    try {
      // Send to server
      const newTask = await taskAPI.createTask(task);
      
      // Replace temp task with real one
      setTasks(tasks => tasks.map(t => 
        t.id === tempTask.id ? newTask : t
      ));
      
      toast.success('Task created!', { id: toastId });
      
      // Update stats from server (more accurate)
      await updateStats();
    } catch (error) {
      // Rollback on error
      setTasks(tasks => tasks.filter(t => t.id !== tempTask.id));
      setStats(prev => ({
        ...prev,
        total: prev.total - 1,
        pending: prev.pending - 1,
        by_priority: {
          ...prev.by_priority,
          [tempTask.priority]: Math.max(0, (prev.by_priority[tempTask.priority] || 0) - 1),
        },
      }));
      toast.error('Failed to create task', { id: toastId });
      console.error('Error creating task:', error);
    }
  };

  // Toggle task with optimistic update
  const handleToggleTask = async (id: number) => {
    const task = tasks.find(t => t.id === id);
    if (!task) return;

    const newCompletedState = !task.completed;

    // Optimistic update - change UI immediately
    setTasks(tasks => tasks.map(t => 
      t.id === id ? { ...t, completed: newCompletedState } : t
    ));

    // Optimistic stats update
    setStats(prev => ({
      ...prev,
      completed: prev.completed + (newCompletedState ? 1 : -1),
      pending: prev.pending + (newCompletedState ? -1 : 1),
    }));

    try {
      // Send to server in background
      await taskAPI.updateTask(id, { completed: newCompletedState });
      
      toast.success(
        newCompletedState ? '✓ Task completed!' : '↺ Task reopened',
        { duration: 2000 }
      );
    } catch (error) {
      // Rollback on error
      setTasks(tasks => tasks.map(t => 
        t.id === id ? task : t
      ));
      setStats(prev => ({
        ...prev,
        completed: prev.completed + (newCompletedState ? -1 : 1),
        pending: prev.pending + (newCompletedState ? 1 : -1),
      }));
      toast.error('Failed to update task');
      console.error('Error toggling task:', error);
    }
  };

  // Delete task with optimistic update
  const handleDeleteTask = async (id: number) => {
    const task = tasks.find(t => t.id === id);
    if (!task) return;

    // Optimistic update - remove from UI immediately
    setTasks(tasks => tasks.filter(t => t.id !== id));

    // Optimistic stats update
    setStats(prev => ({
      ...prev,
      total: prev.total - 1,
      completed: prev.completed - (task.completed ? 1 : 0),
      pending: prev.pending - (task.completed ? 0 : 1),
      by_priority: {
        ...prev.by_priority,
        [task.priority]: Math.max(0, (prev.by_priority[task.priority] || 0) - 1),
      },
    }));

    const toastId = toast.loading('Deleting task...');

    try {
      await taskAPI.deleteTask(id);
      toast.success('Task deleted!', { id: toastId });
    } catch (error) {
      // Rollback on error - restore the task
      setTasks(tasks => {
        const newTasks = [...tasks];
        const insertIndex = tasks.findIndex(t => t.id < id);
        if (insertIndex === -1) {
          newTasks.push(task);
        } else {
          newTasks.splice(insertIndex, 0, task);
        }
        return newTasks;
      });
      
      // Rollback stats
      setStats(prev => ({
        ...prev,
        total: prev.total + 1,
        completed: prev.completed + (task.completed ? 1 : 0),
        pending: prev.pending + (task.completed ? 0 : 1),
        by_priority: {
          ...prev.by_priority,
          [task.priority]: (prev.by_priority[task.priority] || 0) + 1,
        },
      }));
      
      toast.error('Failed to delete task', { id: toastId });
      console.error('Error deleting task:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800 transition-colors duration-300">
      <Toaster 
        position="top-right"
        toastOptions={{
          duration: 3000,
          style: {
            background: '#363636',
            color: '#fff',
          },
          success: {
            duration: 2000,
            iconTheme: {
              primary: '#10b981',
              secondary: '#fff',
            },
          },
          error: {
            duration: 4000,
            iconTheme: {
              primary: '#ef4444',
              secondary: '#fff',
            },
          },
        }}
      />
      
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header with animation and Dark Mode toggle */}
        <motion.header 
          className="mb-8 text-center relative"
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="absolute top-0 right-0">
            <DarkModeToggle isDark={isDarkMode} onToggle={toggleDarkMode} />
          </div>
          <h1 className="text-5xl font-bold text-gray-800 dark:text-gray-100 mb-2 transition-colors">
            📝 Task Manager
          </h1>
          <p className="text-gray-600 dark:text-gray-400 transition-colors">
            DevOps Project - FastAPI + React + PostgreSQL + Docker
          </p>
        </motion.header>

        {/* Error Message with animation */}
        {error && (
          <motion.div 
            className="mb-6 bg-red-100 dark:bg-red-900/30 border border-red-400 dark:border-red-700 text-red-700 dark:text-red-300 px-4 py-3 rounded-lg transition-colors"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
          >
            <p className="font-medium">Error</p>
            <p className="text-sm">{error}</p>
            <button
              onClick={loadData}
              className="mt-2 text-sm underline hover:no-underline dark:text-red-400"
            >
              Try again
            </button>
          </motion.div>
        )}

        {/* Loading State with skeleton */}
        {loading && !error ? (
          <div className="space-y-6">
            {/* Stats skeleton */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              {[1, 2, 3, 4].map(i => (
                <div key={i} className="animate-pulse">
                  <div className="h-32 bg-gray-200 dark:bg-gray-700 rounded-lg"></div>
                </div>
              ))}
            </div>
            {/* Form skeleton */}
            <div className="animate-pulse">
              <div className="h-64 bg-gray-200 rounded-lg"></div>
            </div>
            {/* Tasks skeleton */}
            <div className="space-y-3">
              {[1, 2, 3].map(i => (
                <div key={i} className="animate-pulse">
                  <div className="h-24 bg-gray-200 rounded-lg"></div>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <>
            {/* Statistics */}
            <TaskStats stats={stats} />

            {/* Task Form */}
            <TaskForm onSubmit={handleCreateTask} />

            {/* Task List */}
            <TaskList
              tasks={tasks}
              onToggle={handleToggleTask}
              onDelete={handleDeleteTask}
              filter={filter}
              onFilterChange={setFilter}
            />
          </>
        )}

        {/* Footer */}
        <motion.footer 
          className="mt-12 text-center text-sm text-gray-500"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5, duration: 0.5 }}
        >
          <p>Built with ❤️ for DevOps Learning</p>
          <p className="mt-1">
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:underline"
            >
              API Documentation
            </a>
          </p>
        </motion.footer>
      </div>
    </div>
  );
}

export default App;

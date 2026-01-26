import { useState, useEffect } from 'react';
import type { Task, CreateTaskRequest, TaskStats as TaskStatsType } from './types/Task';
import { taskAPI } from './services/api';
import { TaskForm } from './components/TaskForm';
import { TaskList } from './components/TaskList';
import { TaskStats } from './components/TaskStats';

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

  // Load tasks and stats
  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [tasksData, statsData] = await Promise.all([
        taskAPI.getTasks(),
        taskAPI.getStats(),
      ]);
      setTasks(tasksData);
      setStats(statsData);
    } catch (err) {
      setError('Failed to load tasks. Make sure the backend is running.');
      console.error('Error loading data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // Create task
  const handleCreateTask = async (task: CreateTaskRequest) => {
    const newTask = await taskAPI.createTask(task);
    setTasks([newTask, ...tasks]);
    await loadData(); // Reload to update stats
  };

  // Toggle task completion
  const handleToggleTask = async (id: number) => {
    const task = tasks.find(t => t.id === id);
    if (!task) return;

    const updatedTask = await taskAPI.updateTask(id, { completed: !task.completed });
    setTasks(tasks.map(t => t.id === id ? updatedTask : t));
    await loadData(); // Reload to update stats
  };

  // Delete task
  const handleDeleteTask = async (id: number) => {
    if (!confirm('Are you sure you want to delete this task?')) return;
    
    await taskAPI.deleteTask(id);
    setTasks(tasks.filter(t => t.id !== id));
    await loadData(); // Reload to update stats
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <header className="mb-8 text-center">
          <h1 className="text-5xl font-bold text-gray-800 mb-2">
            📝 Task Manager
          </h1>
          <p className="text-gray-600">
            DevOps Project - FastAPI + React + PostgreSQL + Docker
          </p>
        </header>

        {/* Error Message */}
        {error && (
          <div className="mb-6 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg">
            <p className="font-medium">Error</p>
            <p className="text-sm">{error}</p>
            <button
              onClick={loadData}
              className="mt-2 text-sm underline hover:no-underline"
            >
              Try again
            </button>
          </div>
        )}

        {/* Loading State */}
        {loading && !error ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-gray-300 border-t-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading tasks...</p>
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
        <footer className="mt-12 text-center text-sm text-gray-500">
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
        </footer>
      </div>
    </div>
  );
}

export default App;

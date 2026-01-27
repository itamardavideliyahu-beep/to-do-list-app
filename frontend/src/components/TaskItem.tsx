import type { Task } from '../types/Task';
import { motion } from 'framer-motion';
import { useState } from 'react';

interface TaskItemProps {
  task: Task;
  onToggle: (id: number) => Promise<void>;
  onDelete: (id: number) => Promise<void>;
}

export function TaskItem({ task, onToggle, onDelete }: TaskItemProps) {
  const [isDeleting, setIsDeleting] = useState(false);

  const priorityColors = {
    low: 'bg-green-100 text-green-800',
    medium: 'bg-yellow-100 text-yellow-800',
    high: 'bg-red-100 text-red-800',
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const handleDelete = async () => {
    // Confirmation with toast
    const confirmed = window.confirm('Are you sure you want to delete this task?');
    if (!confirmed) return;

    setIsDeleting(true);
    await onDelete(task.id);
    // No need to setIsDeleting(false) because component will unmount
  };

  return (
    <motion.div 
      className={`bg-white dark:bg-gray-800 rounded-lg shadow-md p-4 border-l-4 transition-all ${
        task.completed ? 'border-gray-400 dark:border-gray-600 opacity-60' : 'border-blue-500 dark:border-blue-400'
      } ${isDeleting ? 'opacity-50' : ''}`}
      whileHover={{ 
        scale: 1.02, 
        boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
        transition: { duration: 0.2 }
      }}
      whileTap={{ scale: 0.98 }}
      layout
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <motion.input
              type="checkbox"
              checked={task.completed}
              onChange={() => onToggle(task.id)}
              className="w-5 h-5 text-blue-600 rounded focus:ring-2 focus:ring-blue-500 cursor-pointer"
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
            />
            <motion.h3 
              className={`text-lg font-semibold transition-colors ${
                task.completed ? 'line-through text-gray-500 dark:text-gray-400' : 'text-gray-800 dark:text-gray-100'
              }`}
              layout
              transition={{ duration: 0.2 }}
            >
              {task.title}
            </motion.h3>
            <motion.span 
              className={`px-2 py-1 text-xs font-medium rounded-full ${priorityColors[task.priority]}`}
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ type: "spring", stiffness: 500, damping: 25 }}
            >
              {task.priority}
            </motion.span>
          </div>
          
          {task.description && (
            <motion.p 
              className={`ml-8 text-sm transition-colors ${
                task.completed ? 'text-gray-400 dark:text-gray-500' : 'text-gray-600 dark:text-gray-300'
              }`}
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              transition={{ duration: 0.3 }}
            >
              {task.description}
            </motion.p>
          )}
          
          <motion.div 
            className="ml-8 mt-2 text-xs text-gray-400"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.2 }}
          >
            Created: {formatDate(task.created_at)}
          </motion.div>
        </div>
        
        <motion.button
          onClick={handleDelete}
          disabled={isDeleting}
          className="ml-4 px-3 py-1 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/30 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          title="Delete task"
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
        >
          {isDeleting ? (
            <motion.span
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
            >
              ...
            </motion.span>
          ) : (
            '🗑️'
          )}
        </motion.button>
      </div>
    </motion.div>
  );
}

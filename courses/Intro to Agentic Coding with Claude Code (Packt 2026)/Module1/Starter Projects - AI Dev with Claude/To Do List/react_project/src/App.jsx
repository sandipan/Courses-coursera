import { useState } from 'react';
import TaskInput from './TaskInput';
import TaskList from './TaskList';
import FilterBar from './FilterBar';
import { playCompleteSound } from './sound';

const App = () => {
  const [tasks, setTasks] = useState([
    { id: 1, text: 'Learn Claude Code', completed: false },
    { id: 2, text: 'Build something cool', completed: false },
  ]);
  const [filter, setFilter] = useState('All');

  // Derived state: visibleTasks is calculated from the tasks array and current filter value
  const visibleTasks = tasks.filter(task => {
    if (filter === 'Active') return !task.completed;
    if (filter === 'Completed') return task.completed;
    return true;
  });

  const addTask = (text) => {
    setTasks([...tasks, { id: Date.now(), text, completed: false }]);
  };

  const toggleTask = (id) => {
    // Only chime when a task goes from active to completed, not when it's unticked.
    const task = tasks.find(t => t.id === id);
    if (task && !task.completed) playCompleteSound();

    setTasks(tasks.map(task =>
      task.id === id ? { ...task, completed: !task.completed } : task
    ));
  };

  const deleteTask = (id) => {
    setTasks(tasks.filter(task => task.id !== id));
  };

  return (
    <div style={{ maxWidth: '480px', margin: '48px auto', fontFamily: 'sans-serif' }}>
      <h1 style={{ marginBottom: '24px' }}>Todo App</h1>
      <TaskInput onAdd={addTask} />
      <FilterBar filter={filter} onChange={setFilter} />
      <TaskList tasks={visibleTasks} onToggle={toggleTask} onDelete={deleteTask} />
    </div>
  );
};

export default App;

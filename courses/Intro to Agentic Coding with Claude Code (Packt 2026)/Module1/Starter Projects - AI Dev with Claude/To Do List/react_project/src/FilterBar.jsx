const FILTERS = ['All', 'Active', 'Completed'];

const FilterBar = ({ filter, onChange }) => {
  return (
    <div role="group" aria-label="Filter tasks" style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
      {FILTERS.map(name => {
        const isActive = filter === name;
        return (
          <button
            key={name}
            onClick={() => onChange(name)}
            aria-pressed={isActive}
            style={{
              padding: '6px 14px',
              fontSize: '14px',
              cursor: 'pointer',
              borderRadius: '4px',
              border: `1px solid ${isActive ? '#2563eb' : '#ccc'}`,
              background: isActive ? '#2563eb' : '#fff',
              color: isActive ? '#fff' : '#333',
              fontWeight: isActive ? 600 : 400,
            }}
          >
            {name}
          </button>
        );
      })}
    </div>
  );
};

export default FilterBar;

export default function EventFilter({ dateRange, setDateRange }) {
  return (
    <div className="flex gap-4 mb-4">
      <label>
        Start:
        <input type="date" value={dateRange.start}
          onChange={e => setDateRange({ ...dateRange, start: e.target.value })} />
      </label>
      <label>
        End:
        <input type="date" value={dateRange.end}
          onChange={e => setDateRange({ ...dateRange, end: e.target.value })} />
      </label>
    </div>
  );
}
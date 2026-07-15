import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, ReferenceLine } from "recharts";

export default function PriceChart({ prices, events, dateRange }) {
  const filtered = prices.filter(p => {
    if (dateRange.start && p.Date < dateRange.start) return false;
    if (dateRange.end && p.Date > dateRange.end) return false;
    return true;
  });

  return (
    <div className="my-6" style={{ width: "100%", height: 400 }}>
      <ResponsiveContainer>
        <LineChart data={filtered}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="Date" minTickGap={60} />
          <YAxis domain={["auto", "auto"]} />
          <Tooltip />
          <Line type="monotone" dataKey="Price" stroke="#2563eb" dot={false} />
          {events.map(e => (
            <ReferenceLine key={e.event_id} x={e.date} stroke="red" strokeDasharray="4 4" />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
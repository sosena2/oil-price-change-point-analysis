export default function ChangePointPanel({ changePoints }) {
  return (
    <div className="mt-6">
      <h2 className="text-lg font-semibold mb-2">Detected Change Points</h2>
      {changePoints.map((cp, i) => (
        <div key={i} className="border rounded p-3 mb-2">
          <p><strong>Date:</strong> {cp.date}</p>
          <p><strong>Before mean:</strong> ${cp.before_mean} → <strong>After mean:</strong> ${cp.after_mean}</p>
          <p><strong>Change:</strong> {cp.pct_change}%</p>
        </div>
      ))}
    </div>
  );
}
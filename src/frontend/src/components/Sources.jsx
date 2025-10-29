// src/components/Sources.jsx
export default function Sources({ sources = [] }) {
  if (sources.length === 0) return null;
  
  return (
    <div className="mt-2 text-xs text-gray-600 bg-gray-50 p-2 rounded">
      {sources.map((src, i) => (
        <div key={i} className="flex items-center gap-1">
          <span>📄</span>
          <span>{src.source}, p.{src.page}</span>
        </div>
      ))}
    </div>
  );
}
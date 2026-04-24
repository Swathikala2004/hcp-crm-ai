import { useState, useEffect } from "react";

export default function SamplesSection({ samples, onChange, aiSamples = [] }) {
  const [input, setInput] = useState("");

  // AI auto-fill
  useEffect(() => {
    if (aiSamples.length > 0) {
      const merged = [...new Set([...samples, ...aiSamples])];
      onChange(merged);
    }
  }, [aiSamples]);

  const handleAdd = () => {
    const name = input.trim();
    if (name && !samples.includes(name)) {
      onChange([...samples, name]);
      setInput("");
    }
  };

  const handleRemove = (idx) => {
    onChange(samples.filter((_, i) => i !== idx));
  };

  return (
    <div className="list-section">
      <label htmlFor="sample">Samples Distributed</label>

      <div className="list-add-row">
        <input
          id="sample"
          name="sample"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />

        <button type="button" onClick={handleAdd}>
          Add
        </button>
      </div>

      {samples.length === 0 ? (
        <p>No samples added.</p>
      ) : (
        <ul>
          {samples.map((s, i) => (
            <li key={i}>
              {s}
              <button onClick={() => handleRemove(i)}>×</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
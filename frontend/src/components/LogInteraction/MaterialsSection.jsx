import { useState, useEffect } from "react";

export default function MaterialsSection({ materials, onChange, aiMaterials = [] }) {
  const [input, setInput] = useState("");

  // AI auto-fill
  useEffect(() => {
    if (aiMaterials.length > 0) {
      const merged = [...new Set([...materials, ...aiMaterials])];
      onChange(merged);
    }
  }, [aiMaterials]);

  const handleAdd = () => {
    const name = input.trim();
    if (name && !materials.includes(name)) {
      onChange([...materials, name]);
      setInput("");
    }
  };

  const handleRemove = (idx) => {
    onChange(materials.filter((_, i) => i !== idx));
  };

  return (
    <div className="list-section">
      <label htmlFor="material">Materials Shared</label>

      <div className="list-add-row">
        <input
          id="material"
          name="material"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />

        <button type="button" onClick={handleAdd}>
          Add
        </button>
      </div>

      {materials.length === 0 ? (
        <p>No materials added.</p>
      ) : (
        <ul>
          {materials.map((m, i) => (
            <li key={i}>
              {m}
              <button onClick={() => handleRemove(i)}>×</button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
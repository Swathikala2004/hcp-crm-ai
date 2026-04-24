/**
 * Follow-up actions textarea + AI-suggested actions.
 */
import { useSelector } from "react-redux";

export default function FollowUpActions({ value, onChange }) {
  const { suggestions } = useSelector((s) => s.chat);

  const handleSuggestionClick = (suggestion) => {
    const current = value.trim();
    const updated = current ? `${current}\n${suggestion}` : suggestion;
    onChange(updated);
  };

  return (
    <div className="form-group">
      
      {/* ✅ FIXED LABEL */}
      <label htmlFor="followUp">Follow-up Actions</label>

      {/* ✅ FIXED TEXTAREA */}
      <textarea
        id="followUp"
        name="followUp"
        rows={2}
        placeholder="Enter next steps or tasks..."
        value={value}
        onChange={(e) => onChange(e.target.value)}
      />

      {/* AI Suggestions */}
      {suggestions.length > 0 && (
        <div className="ai-suggestions">
          <span className="ai-suggestions-label">
            AI Suggested Follow-ups:
          </span>

          {suggestions.map((s, i) => (
            <button
              key={i}
              type="button"
              className="suggestion-chip"
              onClick={() => handleSuggestionClick(s)}
            >
              + {s}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
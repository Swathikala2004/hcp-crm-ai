export default function SentimentSelector({ value, onChange }) {
  const options = [
    { key: "positive", label: "Positive", emoji: "😊" },
    { key: "neutral", label: "Neutral", emoji: "😐" },
    { key: "negative", label: "Negative", emoji: "😞" },
  ];

  return (
    <fieldset className="sentiment-selector">
      <legend className="form-label">
        Observed/Inferred HCP Sentiment
      </legend>

      {/* ✅ HORIZONTAL CONTAINER */}
      <div className="sentiment-options-horizontal">
        {options.map((opt) => {
          const id = `sentiment-${opt.key}`;

          return (
            <label
              key={opt.key}
              htmlFor={id}
              className={`sentiment-pill ${
                value === opt.key ? "selected" : ""
              }`}
            >
              <input
                id={id}
                name="sentiment"
                type="radio"
                value={opt.key}
                checked={value === opt.key}
                onChange={() => onChange(opt.key)}
              />

              <span>{opt.emoji}</span>
              <span>{opt.label}</span>
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}
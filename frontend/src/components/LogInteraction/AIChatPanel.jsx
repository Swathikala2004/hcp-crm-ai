import { useState, useRef, useEffect } from "react";
import { useSelector, useDispatch } from "react-redux";
import { sendMessage, clearChat } from "../../store/chatSlice";

export default function AIChatPanel() {
  const dispatch = useDispatch();

  const { messages, loading, suggestions } = useSelector((s) => s.chat);
  const { current } = useSelector((s) => s.interaction);

  const [input, setInput] = useState("");
  const messagesEndRef = useRef(null);

  // Auto-scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // 🚨 Prevent AI loop
  const isValidUserMessage = (text) => {
    const lower = text.toLowerCase();

    return !(
      lower.includes("would you like me") ||
      lower.includes("interaction logged successfully") ||
      lower.includes("here’s what i captured")
    );
  };

  // Send message
  const handleSend = (customText = null) => {
    const text = (customText || input).trim();

    if (!text || loading) return;

    if (!isValidUserMessage(text)) {
      console.warn("Blocked AI-like message:", text);
      return;
    }

    dispatch(
      sendMessage({
        message: text,
        interactionId: current?.id || null,
      })
    );

    setInput("");
  };

  // Enter key
  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-panel">
      {/* HEADER */}
      <div className="chat-header">
        <div className="chat-header-title">
          <span className="chat-icon">🤖</span>
          <div>
            <strong>AI Assistant</strong>
            <p className="chat-subtitle">Log Interaction via chat</p>
          </div>
        </div>

        <button
          className="btn btn-clear"
          onClick={() => dispatch(clearChat())}
        >
          Clear
        </button>
      </div>

      {/* MESSAGES */}
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="chat-placeholder">
            <p>
              Try: “Met Dr. Smith, discussed Product X, positive sentiment”
            </p>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`chat-message chat-${msg.role}`}>
            {msg.role === "assistant" ? (
              <div className="assistant-card">
                {/* ✅ SINGLE HEADER ONLY */}
                <strong>🤖 AI Assistant</strong>

                {/* ✅ CLEAN TEXT RENDER */}
                {msg.content
                  .split("\n")
                  .filter((line) => line.trim() !== "")
                  .map((line, idx) => (
                    <p key={idx}>{line}</p>
                  ))}

                {/* ✅ SHOW SUGGESTIONS ONLY ON LAST AI MESSAGE */}
                {suggestions?.length > 0 &&
                  i === messages.length - 1 && (
                    <div className="chat-actions">
                      {suggestions.map((s, idx) => (
                        <button
                          key={idx}
                          className="suggestion-chip"
                          onClick={() => handleSend(s)}
                        >
                          {s}
                        </button>
                      ))}
                    </div>
                  )}
              </div>
            ) : (
              <div className="user-bubble">{msg.content}</div>
            )}
          </div>
        ))}

        {loading && (
          <div className="chat-message chat-assistant">
            <div className="assistant-card chat-loading">
              Thinking...
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* INPUT */}
      <div className="chat-input-area">
        <input
          type="text"
          placeholder="Describe interaction or say 'change doctor to Dr. John'"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading}
        />

        <button
          className="btn btn-send"
          onClick={() => handleSend()}
          disabled={loading || !input.trim()}
        >
          ⚡ Log
        </button>
      </div>
    </div>
  );
}
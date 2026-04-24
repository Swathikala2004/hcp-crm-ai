import InteractionForm from "./InteractionForm";
import AIChatPanel from "./AIChatPanel";
import "./LogInteraction.css";

/**
 * LogInteraction Page
 * -------------------
 * Two-column AI-first CRM interface:
 * Left  → Structured form (manual entry + AI autofill)
 * Right → Conversational AI assistant (LangGraph powered)
 *
 * Data Flow:
 * AI Chat → Redux → InteractionForm (auto-fill)
 */
export default function LogInteraction() {
  return (
    <div className="log-interaction">
      
      {/* Page Title */}
      <h2 className="page-title">Log HCP Interaction</h2>

      {/* Main Layout */}
      <div className="log-interaction-layout">

        {/* LEFT: FORM */}
        <div className="log-interaction-form-col">
          <InteractionForm />
        </div>

        {/* RIGHT: AI CHAT */}
        <div className="log-interaction-chat-col">
          <AIChatPanel />
        </div>

      </div>
    </div>
  );
}
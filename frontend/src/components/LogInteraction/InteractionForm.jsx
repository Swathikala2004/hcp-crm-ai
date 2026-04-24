import { useState, useEffect } from "react";
import { useSelector, useDispatch } from "react-redux";
import { createInteraction } from "../../store/interactionSlice";

import SentimentSelector from "./SentimentSelector";
import MaterialsSection from "./MaterialsSection";
import SamplesSection from "./SamplesSection";
import FollowUpActions from "./FollowUpActions";
import HCPSearch from "./HCPSearch";

const INTERACTION_TYPES = [
  { value: "meeting", label: "Meeting" },
  { value: "call", label: "Call" },
  { value: "email", label: "Email" },
  { value: "conference", label: "Conference" },
  { value: "lunch", label: "Lunch" },
  { value: "other", label: "Other" },
];

function todayStr() {
  return new Date().toISOString().split("T")[0];
}

function nowTimeStr() {
  const now = new Date();
  return `${String(now.getHours()).padStart(2, "0")}:${String(
    now.getMinutes()
  ).padStart(2, "0")}`;
}

export default function InteractionForm() {
  const dispatch = useDispatch();

  const { loading } = useSelector((s) => s.interaction);
  const { aiInteraction } = useSelector((s) => s.chat);

  const [hcpId, setHcpId] = useState(null);
  const [interactionType, setInteractionType] = useState("meeting");
  const [date, setDate] = useState(todayStr());
  const [time, setTime] = useState(nowTimeStr());
  const [attendees, setAttendees] = useState("");
  const [topics, setTopics] = useState("");
  const [sentiment, setSentiment] = useState("neutral");
  const [outcomes, setOutcomes] = useState("");
  const [followUp, setFollowUp] = useState("");
  const [materials, setMaterials] = useState([]);
  const [samples, setSamples] = useState([]);
  const [error, setError] = useState("");

  // =========================
  // 🔥 FULL AI AUTO-FILL
  // =========================
  useEffect(() => {
    if (!aiInteraction) return;

    console.log("AI DATA:", aiInteraction);

    // TYPE
    if (aiInteraction.interaction_type) {
      setInteractionType(aiInteraction.interaction_type);
    }

    // DATE
    if (aiInteraction.date) {
      setDate(aiInteraction.date);
    }

    // TIME
    if (aiInteraction.time) {
      setTime(aiInteraction.time);
    }

    // TOPICS
    setTopics(aiInteraction.topics || "");

    // SENTIMENT
    setSentiment(aiInteraction.sentiment || "neutral");

    // OUTCOMES
    setOutcomes(aiInteraction.outcomes || "");

    // FOLLOW-UP
    setFollowUp(aiInteraction.follow_up_actions || "");

    // ATTENDEES
    if (aiInteraction.attendees) {
      setAttendees(aiInteraction.attendees.join(", "));
    }

    // MATERIALS
    if (aiInteraction.materials) {
      setMaterials(
        aiInteraction.materials.map((m) => m.material_name || m)
      );
    }

    // SAMPLES
    if (aiInteraction.samples) {
      setSamples(
        aiInteraction.samples.map((s) => s.sample_name || s)
      );
    }
  }, [aiInteraction]);

  // =========================
  // SUBMIT
  // =========================
  const handleSubmit = (e) => {
    e.preventDefault();
    setError("");

    if (!hcpId) {
      setError("Please select an HCP");
      return;
    }

    const data = {
      hcp_id: hcpId,
      interaction_type: interactionType,
      date,
      time: time || null,
      topics: topics || null,
      sentiment,
      outcomes: outcomes || null,
      follow_up_actions: followUp || null,
      attendees: attendees
        .split(",")
        .map((n) => n.trim())
        .filter(Boolean)
        .map((name) => ({ name })),
      materials: materials.map((m) => ({ material_name: m })),
      samples: samples.map((s) => ({ sample_name: s, quantity: 1 })),
    };

    dispatch(createInteraction(data));
  };

  return (
    <div className="form-card">
      <h3 className="form-title">Interaction Details</h3>

      {error && <div className="form-error">{error}</div>}

      <form onSubmit={handleSubmit}>
        {/* HCP + TYPE */}
        <div className="form-row">
          <div className="form-group flex-2">
            <label htmlFor="hcp">HCP Name</label>
            <HCPSearch
              id="hcp"
              name="hcp"
              onSelect={(id) => setHcpId(id)}
              aiHcpName={aiInteraction?.hcp_name}
            />
          </div>

          <div className="form-group flex-1">
            <label htmlFor="interactionType">Interaction Type</label>
            <select
              id="interactionType"
              name="interactionType"
              value={interactionType}
              onChange={(e) => setInteractionType(e.target.value)}
            >
              {INTERACTION_TYPES.map((t) => (
                <option key={t.value} value={t.value}>
                  {t.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* DATE + TIME */}
        <div className="form-row">
          <div className="form-group">
            <label htmlFor="date">Date</label>
            <input
              id="date"
              name="date"
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="time">Time</label>
            <input
              id="time"
              name="time"
              type="time"
              value={time}
              onChange={(e) => setTime(e.target.value)}
            />
          </div>
        </div>

        {/* ATTENDEES */}
        <div className="form-group">
          <label htmlFor="attendees">Attendees</label>
          <input
            id="attendees"
            name="attendees"
            type="text"
            value={attendees}
            onChange={(e) => setAttendees(e.target.value)}
            placeholder="Enter names (comma separated)"
          />
        </div>

        {/* TOPICS */}
        <div className="form-group">
          <label htmlFor="topics">Topics Discussed</label>
          <textarea
            id="topics"
            name="topics"
            rows={3}
            value={topics}
            onChange={(e) => setTopics(e.target.value)}
          />
        </div>

        {/* MATERIALS + SAMPLES */}
        <div className="sub-card">
          <h4>Materials Shared / Samples Distributed</h4>

          <MaterialsSection
            materials={materials}
            onChange={setMaterials}
          />

          <SamplesSection
            samples={samples}
            onChange={setSamples}
          />
        </div>

        {/* SENTIMENT */}
        <div className="form-group">
          <SentimentSelector
            value={sentiment}
            onChange={setSentiment}
          />
        </div>

        {/* OUTCOMES */}
        <div className="form-group">
          <label htmlFor="outcomes">Outcomes</label>
          <textarea
            id="outcomes"
            name="outcomes"
            rows={2}
            value={outcomes}
            onChange={(e) => setOutcomes(e.target.value)}
          />
        </div>

        {/* FOLLOW-UP */}
        <FollowUpActions value={followUp} onChange={setFollowUp} />

        {/* SUBMIT */}
        <button type="submit" className="btn btn-primary btn-full">
          {loading ? "Saving..." : "Log Interaction"}
        </button>
      </form>
    </div>
  );
}
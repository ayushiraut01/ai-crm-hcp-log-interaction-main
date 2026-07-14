import React, { useState, useRef } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
  setField,
  addAttendee,
  removeAttendee,
  saveInteraction,
  fetchHcpSuggestions,
  resetForm,
} from "../store/interactionSlice";
import { sendMessage } from "../store/chatSlice";
import SentimentSelector from "./SentimentSelector";
import MaterialsSection from "./MaterialsSection";
import FollowUpSection from "./FollowUpSection";

const INTERACTION_TYPES = ["Meeting", "Call", "Email", "Conference"];

export default function InteractionForm() {
  const dispatch = useDispatch();
  const form = useSelector((s) => s.interaction);
  const [attendeeInput, setAttendeeInput] = useState("");
  const [showSuggestions, setShowSuggestions] = useState(false);
  const debounceRef = useRef(null);

  const onHcpNameChange = (value) => {
    dispatch(setField({ field: "hcpName", value }));
    setShowSuggestions(true);
    clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => {
      if (value.trim().length >= 2) dispatch(fetchHcpSuggestions(value.trim()));
    }, 300);
  };

  const pickHcpSuggestion = (name) => {
    dispatch(setField({ field: "hcpName", value: name }));
    setShowSuggestions(false);
  };

  const submitAttendee = () => {
    if (!attendeeInput.trim()) return;
    dispatch(addAttendee(attendeeInput.trim()));
    setAttendeeInput("");
  };

  const handleSummarizeVoiceNote = () => {
    const transcript = window.prompt(
      "Paste / dictate the voice-note transcript (consent required):"
    );
    if (!transcript) return;
    dispatch(
      sendMessage(
        `Please summarize this voice note into concise Topics Discussed bullet points: ${transcript}`
      )
    );
  };

  const handleSave = () => dispatch(saveInteraction());

  return (
    <div className="panel">
      <div className="panel-header">Interaction Details</div>
      <div className="panel-body">
        <div className="form-row">
          <div className="form-field autocomplete-wrap">
            <label>HCP Name</label>
            <input
              type="text"
              placeholder="Search or select HCP..."
              value={form.hcpName}
              onChange={(e) => onHcpNameChange(e.target.value)}
              onFocus={() => setShowSuggestions(true)}
              onBlur={() => setTimeout(() => setShowSuggestions(false), 150)}
            />
            {showSuggestions && form.hcpSuggestions.length > 0 && (
              <div className="autocomplete-list">
                {form.hcpSuggestions.map((h) => (
                  <div
                    key={h.id}
                    className="autocomplete-item"
                    onMouseDown={() => pickHcpSuggestion(h.name)}
                  >
                    {h.name} {h.hospital ? `· ${h.hospital}` : ""}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="form-field">
            <label>Interaction Type</label>
            <select
              value={form.interactionType}
              onChange={(e) =>
                dispatch(setField({ field: "interactionType", value: e.target.value }))
              }
            >
              {INTERACTION_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-row">
          <div className="form-field">
            <label>Date</label>
            <input
              type="date"
              value={form.date}
              onChange={(e) => dispatch(setField({ field: "date", value: e.target.value }))}
            />
          </div>
          <div className="form-field">
            <label>Time</label>
            <input
              type="time"
              value={form.time}
              onChange={(e) => dispatch(setField({ field: "time", value: e.target.value }))}
            />
          </div>
        </div>

        <div className="form-field full" style={{ marginBottom: 14 }}>
          <label>Attendees</label>
          <div className="tag-input-row" style={{ marginBottom: 8 }}>
            {form.attendees.map((a) => (
              <span className="tag-chip" key={a}>
                {a}
                <button type="button" onClick={() => dispatch(removeAttendee(a))}>
                  ×
                </button>
              </span>
            ))}
          </div>
          <div className="inline-add">
            <input
              type="text"
              placeholder="Enter names or search..."
              value={attendeeInput}
              onChange={(e) => setAttendeeInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), submitAttendee())}
            />
            <button type="button" className="btn" onClick={submitAttendee}>
              + Add
            </button>
          </div>
        </div>

        <div className="form-field full" style={{ marginBottom: 8 }}>
          <label>Topics Discussed</label>
          <textarea
            placeholder="Enter key discussion points..."
            value={form.topicsDiscussed}
            onChange={(e) =>
              dispatch(setField({ field: "topicsDiscussed", value: e.target.value }))
            }
          />
        </div>
        <button type="button" className="btn-ghost" onClick={handleSummarizeVoiceNote}>
          🎙 Summarize from Voice Note (Requires Consent)
        </button>

        <MaterialsSection />

        <div className="section-title">Observed/Inferred HCP Sentiment</div>
        <SentimentSelector />

        <div className="section-title">Outcomes &amp; Follow-up</div>
        <FollowUpSection />

        <div className="save-row">
          {form.status === "saved" && <span className="save-status">Saved ✓</span>}
          {form.status === "error" && (
            <span className="save-status" style={{ color: "var(--color-negative)" }}>
              Failed to save: {form.error}
            </span>
          )}
          <button type="button" className="btn" onClick={() => dispatch(resetForm())}>
            Clear
          </button>
          <button
            type="button"
            className="btn btn-primary"
            disabled={form.status === "saving"}
            onClick={handleSave}
          >
            {form.status === "saving" ? "Saving..." : "Log Interaction"}
          </button>
        </div>
      </div>
    </div>
  );
}

import React, { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import { sendMessage, addUserMessage } from "../store/chatSlice";
import { hydrateFromInteraction } from "../store/interactionSlice";

export default function ChatAssistant() {
  const dispatch = useDispatch();
  const { messages, status, lastInteraction } = useSelector((s) => s.chat);
  const [input, setInput] = useState("");
  const scrollRef = useRef(null);
  const lastSyncedRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  // Whenever the agent logs/edits an interaction, sync the structured form.
  useEffect(() => {
    if (lastInteraction && lastInteraction.id !== lastSyncedRef.current) {
      dispatch(hydrateFromInteraction(lastInteraction));
      lastSyncedRef.current = lastInteraction.id;
    }
  }, [lastInteraction, dispatch]);

  const handleSend = () => {
    const text = input.trim();
    if (!text || status === "sending") return;
    dispatch(addUserMessage(text));
    dispatch(sendMessage(text));
    setInput("");
  };

  return (
    <div className="panel chat-panel">
      <div className="panel-header">
        <span>
          🤖 AI Assistant
          <div className="chat-subtitle">Log interaction via chat</div>
        </span>
      </div>

      <div className="chat-messages" ref={scrollRef}>
        {messages.map((m, idx) => (
          <div key={idx} className={`chat-bubble ${m.role}`}>
            {m.content}
          </div>
        ))}
        {status === "sending" && <div className="chat-bubble assistant pending">Thinking…</div>}
      </div>

      <div className="chat-input-row">
        <input
          type="text"
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
        />
        <button type="button" onClick={handleSend} disabled={status === "sending"}>
          ⚠ Log
        </button>
      </div>
    </div>
  );
}

import React from "react";
import { useDispatch, useSelector } from "react-redux";
import { setSentiment } from "../store/interactionSlice";

const OPTIONS = [
  { value: "Positive", emoji: "🙂", cls: "positive" },
  { value: "Neutral", emoji: "😐", cls: "neutral" },
  { value: "Negative", emoji: "🙁", cls: "negative" },
];

export default function SentimentSelector() {
  const dispatch = useDispatch();
  const sentiment = useSelector((s) => s.interaction.sentiment);

  return (
    <div className="sentiment-row">
      {OPTIONS.map((opt) => (
        <label
          key={opt.value}
          className={`sentiment-option ${opt.cls} ${sentiment === opt.value ? "active" : ""}`}
        >
          <input
            type="radio"
            name="sentiment"
            value={opt.value}
            checked={sentiment === opt.value}
            onChange={() => dispatch(setSentiment(opt.value))}
          />
          <span>{opt.emoji}</span> {opt.value}
        </label>
      ))}
    </div>
  );
}

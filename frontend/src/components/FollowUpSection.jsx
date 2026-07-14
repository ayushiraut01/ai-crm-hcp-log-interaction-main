import React from "react";
import { useDispatch, useSelector } from "react-redux";
import { setField } from "../store/interactionSlice";

export default function FollowUpSection() {
  const dispatch = useDispatch();
  const outcomes = useSelector((s) => s.interaction.outcomes);
  const followUpActions = useSelector((s) => s.interaction.followUpActions);
  const aiSuggestedFollowups = useSelector((s) => s.interaction.aiSuggestedFollowups);

  return (
    <>
      <div className="form-field full">
        <label>Outcomes</label>
        <textarea
          placeholder="Key outcomes or agreements..."
          value={outcomes}
          onChange={(e) => dispatch(setField({ field: "outcomes", value: e.target.value }))}
        />
      </div>

      <div className="form-field full">
        <label>Follow-up Actions</label>
        <textarea
          placeholder="Enter next steps or tasks..."
          value={followUpActions}
          onChange={(e) => dispatch(setField({ field: "followUpActions", value: e.target.value }))}
        />
      </div>

      {aiSuggestedFollowups && aiSuggestedFollowups.length > 0 && (
        <div className="ai-followups">
          <div className="ai-followups-title">AI Suggested Follow-ups</div>
          <ul>
            {aiSuggestedFollowups.map((f, idx) => (
              <li key={idx}>{f}</li>
            ))}
          </ul>
        </div>
      )}
    </>
  );
}

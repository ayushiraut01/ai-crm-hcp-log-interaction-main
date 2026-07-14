import React from "react";
import InteractionForm from "./InteractionForm";
import ChatAssistant from "./ChatAssistant";

export default function LogInteractionScreen() {
  return (
    <div className="screen">
      <div className="screen-header">Log HCP Interaction</div>
      <div className="screen-grid">
        <InteractionForm />
        <ChatAssistant />
      </div>
    </div>
  );
}

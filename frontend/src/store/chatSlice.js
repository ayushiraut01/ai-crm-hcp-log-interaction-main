import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { v4 as uuidv4 } from "uuid";
import { sendChatMessage } from "../api/api";

const initialState = {
  sessionId: uuidv4(),
  messages: [
    {
      role: "assistant",
      content:
        'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
    },
  ],
  status: "idle", // idle | sending | error
  lastInteraction: null,
};

export const sendMessage = createAsyncThunk(
  "chat/sendMessage",
  async (message, { getState }) => {
    const sessionId = getState().chat.sessionId;
    const data = await sendChatMessage(sessionId, message);
    return data;
  }
);

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: "user", content: action.payload });
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => {
        state.status = "sending";
      })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.status = "idle";
        state.messages.push({ role: "assistant", content: action.payload.reply });
        if (action.payload.interaction) {
          state.lastInteraction = action.payload.interaction;
        }
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.status = "error";
        state.messages.push({
          role: "assistant",
          content: "Sorry, something went wrong reaching the AI assistant. Please try again.",
        });
      });
  },
});

export const { addUserMessage } = chatSlice.actions;
export default chatSlice.reducer;

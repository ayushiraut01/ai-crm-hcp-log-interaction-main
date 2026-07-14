import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import { createInteraction, updateInteraction, searchHcp } from "../api/api";

const initialState = {
  id: null,
  hcpName: "",
  interactionType: "Meeting",
  date: new Date().toISOString().slice(0, 10),
  time: new Date().toTimeString().slice(0, 5),
  attendees: [],
  topicsDiscussed: "",
  materials: [],
  samples: [],
  sentiment: "Neutral",
  outcomes: "",
  followUpActions: "",
  aiSuggestedFollowups: [],
  hcpSuggestions: [],
  status: "idle", // idle | saving | saved | error
  error: null,
};

export const saveInteraction = createAsyncThunk(
  "interaction/save",
  async (_, { getState }) => {
    const s = getState().interaction;
    const payload = {
      hcp_name: s.hcpName || "Unknown HCP",
      interaction_type: s.interactionType,
      interaction_date: s.date,
      interaction_time: s.time,
      attendees: s.attendees,
      topics_discussed: s.topicsDiscussed,
      materials: s.materials.map((m) => ({ name: m })),
      samples: s.samples.map((sm) => ({ name: sm.name, quantity: sm.quantity || 1 })),
      sentiment: s.sentiment,
      outcomes: s.outcomes,
      follow_up_actions: s.followUpActions,
      source: "form",
    };
    if (s.id) {
      return updateInteraction(s.id, payload);
    }
    return createInteraction(payload);
  }
);

export const fetchHcpSuggestions = createAsyncThunk(
  "interaction/fetchHcpSuggestions",
  async (query) => {
    if (!query || query.length < 2) return [];
    return searchHcp(query);
  }
);

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    setField(state, action) {
      const { field, value } = action.payload;
      state[field] = value;
    },
    addAttendee(state, action) {
      if (action.payload && !state.attendees.includes(action.payload)) {
        state.attendees.push(action.payload);
      }
    },
    removeAttendee(state, action) {
      state.attendees = state.attendees.filter((a) => a !== action.payload);
    },
    addMaterial(state, action) {
      if (action.payload && !state.materials.includes(action.payload)) {
        state.materials.push(action.payload);
      }
    },
    removeMaterial(state, action) {
      state.materials = state.materials.filter((m) => m !== action.payload);
    },
    addSample(state, action) {
      state.samples.push({ name: action.payload, quantity: 1 });
    },
    removeSample(state, action) {
      state.samples = state.samples.filter((s) => s.name !== action.payload);
    },
    setSentiment(state, action) {
      state.sentiment = action.payload;
    },
    /** Merge a structured interaction record returned by the chat agent into the form. */
    hydrateFromInteraction(state, action) {
      const i = action.payload;
      if (!i) return;
      state.id = i.id;
      state.hcpName = i.hcp_name ?? state.hcpName;
      state.interactionType = i.interaction_type ?? state.interactionType;
      state.date = i.interaction_date ?? state.date;
      state.time = i.interaction_time ?? state.time;
      state.attendees = i.attendees ?? state.attendees;
      state.topicsDiscussed = i.topics_discussed ?? state.topicsDiscussed;
      state.sentiment = i.sentiment ?? state.sentiment;
      state.outcomes = i.outcomes ?? state.outcomes;
      state.followUpActions = i.follow_up_actions ?? state.followUpActions;
      state.aiSuggestedFollowups = i.ai_suggested_followups ?? state.aiSuggestedFollowups;
    },
    resetForm() {
      return initialState;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(saveInteraction.pending, (state) => {
        state.status = "saving";
        state.error = null;
      })
      .addCase(saveInteraction.fulfilled, (state, action) => {
        state.status = "saved";
        state.id = action.payload.id;
      })
      .addCase(saveInteraction.rejected, (state, action) => {
        state.status = "error";
        state.error = action.error.message;
      })
      .addCase(fetchHcpSuggestions.fulfilled, (state, action) => {
        state.hcpSuggestions = action.payload;
      });
  },
});

export const {
  setField,
  addAttendee,
  removeAttendee,
  addMaterial,
  removeMaterial,
  addSample,
  removeSample,
  setSentiment,
  hydrateFromInteraction,
  resetForm,
} = interactionSlice.actions;

export default interactionSlice.reducer;

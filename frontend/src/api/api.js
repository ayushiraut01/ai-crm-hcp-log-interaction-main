import axios from "axios";

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

export const createInteraction = (payload) =>
  client.post("/api/interactions", payload).then((r) => r.data);

export const updateInteraction = (id, payload) =>
  client.put(`/api/interactions/${id}`, payload).then((r) => r.data);

export const listInteractions = () =>
  client.get("/api/interactions").then((r) => r.data);

export const searchHcp = (query) =>
  client.get("/api/hcp/search", { params: { q: query } }).then((r) => r.data);

export const sendChatMessage = (sessionId, message) =>
  client.post("/api/chat", { session_id: sessionId, message }).then((r) => r.data);

export default client;

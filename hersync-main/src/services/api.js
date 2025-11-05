import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:5000/api";

const client = axios.create({
  baseURL: API_BASE,
  timeout: 10000,
});

// auth
export const register = (payload) => client.post("/users/register", payload);
export const login = (payload) => client.post("/users/login", payload);
export const getProfile = () => client.get("/users/profile");

// cycles
export const fetchCycles = () => client.get("/cycles");
export const createCycle = (payload) => client.post("/cycles", payload);
export const updateCycle = (id, payload) =>
  client.put(`/cycles/${id}`, payload);
export const deleteCycle = (id) => client.delete(`/cycles/${id}`);

// symptoms
export const fetchSymptoms = () => client.get("/symptoms");
export const createSymptom = (payload) => client.post("/symptoms", payload);
export const deleteSymptom = (id) => client.delete(`/symptoms/${id}`);

// reminders / medication
export const fetchMedReminders = () => client.get("/reminders/medications");
export const createMedReminder = (payload) =>
  client.post("/reminders/medications", payload);
export const deleteMedReminder = (id) =>
  client.delete(`/reminders/medications/${id}`);

// insights & notifications
export const fetchInsightsSummary = () => client.get("/insights/summary");
export const fetchInsightsPredictions = () =>
  client.get("/insights/predictions");
export const fetchUpcomingNotifications = () =>
  client.get("/notifications/upcoming");
export const updateNotificationSettings = (payload) =>
  client.put("/notifications/settings", payload);

export default client;


import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

// Machine APIs
export const getMachines = async () =>
  (await API.get("/machines")).data;

// Energy APIs
export const getEnergy = async () =>
  (await API.get("/energy")).data;

export const getEnergySummary = async () =>
  (await API.get("/energy/summary")).data;

// Energy Prediction API
export const getEnergyPrediction = async (machineId) =>
  (await API.get(`/energy/predict/${machineId}`)).data;

// Alert APIs
export const getSavedAlerts = async (machineId) =>
  (await API.get(`/energy/alerts/${machineId}`)).data;

export const detectAndSaveAlerts = async (machineId) =>
  (await API.get(`/energy/alerts/${machineId}`)).data;

export const acknowledgeAlert = async (alertId) =>
  (await API.put(`/energy/alerts/acknowledge/${alertId}`)).data;

// Downtime APIs

export const getDowntimeHistory = async () =>
  (await API.get("/downtime/")).data;

export const getDowntimeAnalytics = async () =>
  (await API.get("/downtime/analytics/summary")).data;

export const getMachineAvailability = async (machineId, plannedMinutes = 480) =>
  (await API.get(
    `/downtime/availability/${machineId}`,
    { params: { planned_minutes: plannedMinutes } }
  )).data;

export const startDowntime = async (machineId, reason) =>
  (await API.post(
    `/downtime/start/${machineId}`,
    null,
    { params: { reason } }
  )).data;

export const endDowntime = async (machineId) =>
  (await API.post(`/downtime/end/${machineId}`)).data;


// AI Failure Prediction API
export const getLatestFailurePredictions = async () =>
  (await API.get("/failure-predictions/latest")).data;

export const getRecommendations = async () =>
  (await API.get("/recommendations/")).data;


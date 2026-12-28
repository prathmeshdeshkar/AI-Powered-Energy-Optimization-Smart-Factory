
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
  (await API.get(`/energy/saved-alerts/${machineId}`)).data;

export const detectAndSaveAlerts = async (machineId) =>
  (await API.get(`/energy/alerts/${machineId}`)).data;

export const acknowledgeAlert = async (alertId) =>
  (await API.put(`/energy/alerts/acknowledge/${alertId}`)).data;

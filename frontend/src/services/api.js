
import axios from "axios";

const API = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export const getMachines = async () =>
  (await API.get("/machines")).data;

export const getEnergy = async () =>
  (await API.get("/energy")).data;

export const getEnergySummary = async () =>
  (await API.get("/energy/summary")).data;

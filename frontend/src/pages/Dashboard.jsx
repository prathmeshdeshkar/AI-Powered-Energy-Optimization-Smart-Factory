
import EnergyChart from "../components/EnergyChart";
import { useEffect, useState } from "react";

import {
  getMachines,
  getEnergy,
  getEnergySummary,
  getSavedAlerts,
  acknowledgeAlert,
  getEnergyPrediction,
} from "../services/api";

function Dashboard() {
  const [machines, setMachines] = useState([]);
  const [selectedMachineId, setSelectedMachineId] = useState("1");
  const [energy, setEnergy] = useState([]);
  const [summary, setSummary] = useState({});
  const [alerts, setAlerts] = useState([]);
  const [prediction, setPrediction] = useState(null);
const [predictionError, setPredictionError] = useState("");
const [loadingPrediction, setLoadingPrediction] = useState(false);
  const [error, setError] = useState("");
  const [alertError, setAlertError] = useState("");

  const [loadingAlerts, setLoadingAlerts] = useState(false);
  const [acknowledgingId, setAcknowledgingId] = useState(null);

  
  const loadData = async () => {
    try {
      const [machineData, energyData, summaryData] =
        await Promise.all([
          getMachines(),
          getEnergy(),
          getEnergySummary(),
        ]);

      setMachines(machineData);
      setEnergy(energyData);
      setSummary(summaryData);
      setError("");
    } catch (err) {
      console.error("Dashboard loading error:", err);
      setError("Unable to load dashboard data. Check backend API.");
    }
  };

  useEffect(() => {
    loadData();

    const interval = setInterval(() => {
      loadData();
    }, 5000);

    return () => clearInterval(interval);
  }, []);


  
  useEffect(() => {
    if (!selectedMachineId) return;

    const loadSelectedAlerts = async () => {
      try {
        setLoadingAlerts(true);
        setAlertError("");

        const alertData = await getSavedAlerts(
          Number(selectedMachineId)
        );

        setAlerts(alertData.alerts ?? []);
      } catch (err) {
        console.error("Alert loading error:", err);
        setAlertError("Unable to load selected machine alerts.");
        setAlerts([]);
      } finally {
        setLoadingAlerts(false);
      }
    };

    loadSelectedAlerts();
  }, [selectedMachineId]);



useEffect(() => {
  if (!selectedMachineId) return;

  const loadPrediction = async () => {
    try {
      setLoadingPrediction(true);
      setPredictionError("");

      const predictionData = await getEnergyPrediction(
        Number(selectedMachineId)
      );

      setPrediction(predictionData);
    } catch (err) {
      console.error("Prediction error:", err);
      setPrediction(null);
      setPredictionError("Unable to load energy prediction.");
    } finally {
      setLoadingPrediction(false);
    }
  };

  loadPrediction();
}, [selectedMachineId]);


  const handleAcknowledge = async (alertId) => {
    try {
      setAcknowledgingId(alertId);
      setAlertError("");

      await acknowledgeAlert(alertId);

      const machineId = Number(selectedMachineId);

      if (machineId) {
        const alertData = await getSavedAlerts(machineId);
        setAlerts(alertData.alerts ?? []);
      }
    } catch (err) {
      setAlertError("Unable to acknowledge the alert.");
    } finally {
      setAcknowledgingId(null);
    }
  };

  const acknowledgedCount = alerts.filter(
    (alert) => alert.is_acknowledged
  ).length;

  const pendingCount = alerts.length - acknowledgedCount;

  return (
    <div className="dashboard">
      <header>
        <div>
          <h1>Smart Factory</h1>
          <p>Energy Management Dashboard</p>
        </div>

        <span className="live">● LIVE MONITORING</span>
      </header>

      {error && <p className="error">{error}</p>}

      {/* Energy Summary */}
      <section className="cards">
        <div className="card">
          <p>Total Power</p>
          <h2>{summary.total_power_kw ?? "--"} kW</h2>
        </div>

        <div className="card">
          <p>Total Machines</p>
          <h2>{summary.machine_count ?? machines.length}</h2>
        </div>

        <div className="card">
          <p>Active Machines</p>
          <h2>{machines.length}</h2>
        </div>
      </section>
      

{/* Energy Forecasting */}
<section className="cards">
  <div className="card">
    <p>Latest Actual Power</p>
    <h2>
      {prediction
        ? `${prediction.latest_actual_power_kw} kW`
        : "--"}
    </h2>
  </div>

  <div className="card">
    <p>Predicted Power (Next 5 Min)</p>
    <h2>
      {prediction
        ? `${prediction.predicted_power_kw} kW`
        : "--"}
    </h2>
  </div>

  <div className="card">
    <p>Power Difference</p>
    <h2>
      {prediction
        ? `${prediction.predicted_power_kw - prediction.latest_actual_power_kw > 0 ? "+" : ""}${(
            prediction.predicted_power_kw -
            prediction.latest_actual_power_kw
          ).toFixed(2)} kW`
        : "--"}
    </h2>
  </div>
</section>

        {loadingPrediction && (
          <p>Generating energy prediction...</p>
        )}

        {predictionError && (
          <p className="error">{predictionError}</p>
        )}

        {prediction && (
          <section className="panel">
            <h2>Energy Forecast Details</h2>
            <p>
              Machine: {prediction.machine_name}
            </p>
            <p>
              Prediction time:{" "}
              {new Date(prediction.prediction_for).toLocaleString()}
            </p>
            <p>{prediction.message}</p>
          </section>
        )}


      {/* Energy Chart */}
      <section className="panel">
        <EnergyChart data={energy} />
      </section>

      {/* Machine Monitoring */}
      {/* Machine Monitoring */}
        <section className="panel">
          <h2>Machine Energy Monitoring</h2>

          <div className="machine-selector">
            <label htmlFor="machineSelect">Select Machine: </label>

            <select
              id="machineSelect"
              value={selectedMachineId}
              onChange={(e) => setSelectedMachineId(e.target.value)}
            >
              {machines.map((machine) => (
                <option key={machine.id} value={String(machine.id)}>
                  {machine.name} - {machine.department}
                </option>
              ))}
            </select>
          </div>

        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Machine</th>
                <th>Department</th>
                <th>Voltage</th>
                <th>Current</th>
                <th>Power</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
                {energy
                  .filter(
                    (item) => String(item.machine_id) === selectedMachineId
                  )
                  .map((item, index) => {
                const machine = machines.find(
                  (m) => m.id === item.machine_id
                );

                return (
                  <tr key={item.id ?? index}>
                    <td>{item.machine_name ?? machine?.name ?? "--"}</td>
                    <td>{machine?.department ?? "--"}</td>
                    <td>{item.voltage} V</td>
                    <td>{item.current} A</td>
                    <td>{item.power_kw} kW</td>
                    <td>
                      <span className="status">
                        {item.status ?? machine?.status ?? "--"}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      {/* Alert Summary */}
      <section className="cards">
        <div className="card">
          <p>Total Alerts</p>
          <h2>{alerts.length}</h2>
        </div>

        <div className="card">
          <p>Acknowledged Alerts</p>
          <h2>{acknowledgedCount}</h2>
        </div>

        <div className="card">
          <p>Pending Alerts</p>
          <h2>{pendingCount}</h2>
        </div>
      </section>

      {/* Alert History */}
      <section className="panel">
        <h2>Energy Anomaly Alerts</h2>

        <p>Machine energy consumption warnings</p>

        {alertError && (
          <p className="error">{alertError}</p>
        )}

        {loadingAlerts && <p>Loading alerts...</p>}

        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Alert ID</th>
                <th>Type</th>
                <th>Severity</th>
                <th>Timestamp</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {alerts.length > 0 ? (
                alerts.map((alert) => (
                  <tr key={alert.alert_id}>
                    <td>{alert.alert_id}</td>
                    <td>{alert.alert_type}</td>
                    <td>
                      <span className="severity-warning">
                        {alert.severity}
                      </span>
                    </td>
                    <td>
                      {new Date(alert.occurred_at).toLocaleString()}
                    </td>
                      <td>
                        <span
                          className={
                            alert.is_acknowledged
                              ? "alert-acknowledged"
                              : "alert-pending"
                          }
                        >
                          {alert.is_acknowledged
                            ? "Acknowledged"
                            : "Pending"}
                        </span>
                      </td>
                    <td>
                      {!alert.is_acknowledged && (
                        <button
                          onClick={() =>
                            handleAcknowledge(alert.alert_id)
                          }
                          disabled={acknowledgingId === alert.alert_id}
                        >
                          {acknowledgingId === alert.alert_id
                            ? "Saving..."
                            : "Acknowledge"}
                        </button>
                      )}

                      {alert.is_acknowledged && "Reviewed"}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6">No saved alerts found.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

export default Dashboard;

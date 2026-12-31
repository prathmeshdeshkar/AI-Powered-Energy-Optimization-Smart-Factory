
import EnergyChart from "../components/EnergyChart";
import { useEffect, useState } from "react";
import nexoraLogo from "../assets/nexora-logo.png";

import {
  getMachines,
  getEnergy,
  getEnergySummary,
  getSavedAlerts,
  acknowledgeAlert,
  getEnergyPrediction,
  getDowntimeAnalytics,
  getMachineAvailability,
  startDowntime,
  endDowntime,
  getLatestFailurePredictions,
  getDowntimeHistory,
  getRecommendations,
} from "../services/api";

import {
  Activity,
  Zap,
  Factory,
  Menu,
  X,
  Gauge,
  TrendingUp,
  TrendingDown,
  Bell,
  CheckCircle2,
  AlertTriangle,
  Cpu,
  Wifi,
  Clock3,
  RefreshCw,
} from "lucide-react";

function Dashboard() {
  const [machines, setMachines] = useState([]);
  const [selectedMachineId, setSelectedMachineId] = useState("1");
  const [energy, setEnergy] = useState([]);
  const [summary, setSummary] = useState({});
  const [alerts, setAlerts] = useState([]);
  const [prediction, setPrediction] = useState(null);
  const [failurePredictions, setFailurePredictions] = useState([]);
  const [failurePredictionError, setFailurePredictionError] = useState("");
  const [downtimeAnalytics, setDowntimeAnalytics] = useState([]);
  const [downtimeHistory, setDowntimeHistory] = useState([]);
  const [availability, setAvailability] = useState(null);
  const [downtimeReason, setDowntimeReason] = useState("");
  const [downtimeLoading, setDowntimeLoading] = useState(false);
  const [downtimeError, setDowntimeError] = useState("");
  const [predictionError, setPredictionError] = useState("");
  const [loadingPrediction, setLoadingPrediction] = useState(false);
  const [error, setError] = useState("");
  const [alertError, setAlertError] = useState("");
  const [loadingAlerts, setLoadingAlerts] = useState(false);
  const [acknowledgingId, setAcknowledgingId] = useState(null);
  const [alertFilter, setAlertFilter] = useState("all");
  const [lastUpdated, setLastUpdated] = useState(new Date());
  const [recommendations, setRecommendations] = useState([]);
  const [recommendationError, setRecommendationError] = useState("");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const loadFailurePredictions = async () => {
    try {
      const data = await getLatestFailurePredictions();

      setFailurePredictions(data.predictions ?? []);
      setFailurePredictionError("");
    } catch (err) {
      console.error("Failure prediction error:", err);
      setFailurePredictionError(
        "Unable to load machine failure predictions."
      );
    }
  };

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
      setLastUpdated(new Date());
      setError("");
    } catch (err) {
      console.error("Dashboard loading error:", err);
      setError("Unable to load dashboard data. Check backend API.");
    }
  };

  useEffect(() => {
    loadData();
    loadFailurePredictions();

    const interval = setInterval(() => {
      loadData();
      loadFailurePredictions();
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

  useEffect(() => {
    const loadRecommendations = async () => {
      try {
        const data = await getRecommendations();
        setRecommendations(data.recommendations ?? []);
        setRecommendationError("");
      } catch (error) {
        console.error("Recommendation loading error:", error);
        setRecommendationError("Unable to load AI recommendations.");
      }
    };

    loadRecommendations();

    const interval = setInterval(loadRecommendations, 5000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const loadRecommendations = async () => {
      try {
        const data = await getRecommendations();

        setRecommendations(data.recommendations || []);
        setRecommendationError("");
      } catch (error) {
        console.error("Recommendation loading error:", error);
        setRecommendationError("Unable to load recommendations.");
      }
    };

    loadRecommendations();

    const interval = setInterval(loadRecommendations, 5000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (!selectedMachineId) return;

    const loadDowntimeData = async () => {
      try {
        const [
          availabilityData,
          analyticsData,
          historyData
        ] = await Promise.all([
          getMachineAvailability(Number(selectedMachineId)),
          getDowntimeAnalytics(),
          getDowntimeHistory()
        ]);

        setAvailability(availabilityData);
        setDowntimeAnalytics(analyticsData);
        setDowntimeHistory(historyData);

        setDowntimeError("");
      } catch (err) {
        console.error("Downtime loading error:", err);
        setDowntimeError("Unable to load downtime information.");
      }
    };

    loadDowntimeData();

    const interval = setInterval(loadDowntimeData, 5000);

    return () => clearInterval(interval);
  }, [selectedMachineId]);

  const handleAcknowledge = async (alertId) => {
    try {
      setAcknowledgingId(alertId);
      setAlertError("");

      await acknowledgeAlert(alertId);

      const alertData = await getSavedAlerts(
        Number(selectedMachineId)
      );

      setAlerts(alertData.alerts ?? []);
    } catch (err) {
      setAlertError("Unable to acknowledge the alert.");
    } finally {
      setAcknowledgingId(null);
    }
  };
  const handleStartDowntime = async () => {
    if (!selectedMachineId) return;

    try {
      setDowntimeLoading(true);
      setDowntimeError("");

      await startDowntime(
        Number(selectedMachineId),
        downtimeReason || "Manual stoppage"
      );

      setDowntimeReason("");

      await loadData();

      const [availabilityData, analyticsData] = await Promise.all([
        getMachineAvailability(Number(selectedMachineId)),
        getDowntimeAnalytics(),
      ]);

      setAvailability(availabilityData);
      setDowntimeAnalytics(analyticsData);
    } catch (err) {
      setDowntimeError(
        err.response?.data?.detail || "Unable to start downtime."
      );
    } finally {
      setDowntimeLoading(false);
    }
  };

  const handleEndDowntime = async () => {
    if (!selectedMachineId) return;

    try {
      setDowntimeLoading(true);
      setDowntimeError("");

      await endDowntime(Number(selectedMachineId));

      await loadData();

      const [availabilityData, analyticsData] = await Promise.all([
        getMachineAvailability(Number(selectedMachineId)),
        getDowntimeAnalytics(),
      ]);

      setAvailability(availabilityData);
      setDowntimeAnalytics(analyticsData);
    } catch (err) {
      setDowntimeError(
        err.response?.data?.detail || "Unable to end downtime."
      );
    } finally {
      setDowntimeLoading(false);
    }
  };
  const selectedMachine = machines.find(
    (machine) => String(machine.id) === selectedMachineId
  );

  const machineReadings = energy.filter(
    (item) => String(item.machine_id) === selectedMachineId
  );

  const latestReading = machineReadings[0];

  const acknowledgedCount = alerts.filter(
    (alert) => alert.is_acknowledged
  ).length;

  const pendingCount = alerts.length - acknowledgedCount;

  const activeMachines = machines.filter(
    (machine) =>
      machine.status?.toLowerCase() === "running"
  ).length;


  const machineAnalytics = machines.map((machine) => {
    const readings = energy.filter(
      (item) => String(item.machine_id) === String(machine.id)
    );

    const powerValues = readings
      .map((item) => Number(item.power_kw))
      .filter((value) => Number.isFinite(value));

    const averagePower = powerValues.length
      ? powerValues.reduce((sum, value) => sum + value, 0) /
        powerValues.length
      : 0;

    const highestPower = powerValues.length
      ? Math.max(...powerValues)
      : 0;

    const lowestPower = powerValues.length
      ? Math.min(...powerValues)
      : 0;

    const totalEnergy = readings.reduce(
      (sum, item) => sum + (Number(item.energy_kwh) || 0),
      0
    );

    return {
      ...machine,
      averagePower,
      highestPower,
      lowestPower,
      totalEnergy,
      readingCount: powerValues.length,
    };
  });

  const highestConsumer = [...machineAnalytics]
    .filter((machine) => machine.readingCount > 0)
    .sort((a, b) => b.averagePower - a.averagePower)[0];


  const powerDifference =
    prediction
      ? prediction.predicted_power_kw -
        prediction.latest_actual_power_kw
      : null;

  const selectedDowntimeHistory = downtimeHistory.filter(
    (record) =>
      Number(record.machine_id) === Number(selectedMachineId)
  );

  const selectedDowntimeAnalytics = downtimeAnalytics.find(
    (item) =>
      Number(item.machine_id) === Number(selectedMachineId)
  );

  const downtimeReasons = selectedDowntimeAnalytics?.downtime_reasons
    ? Object.entries(selectedDowntimeAnalytics.downtime_reasons)
    : [];
      
  const filteredAlerts = alerts.filter((alert) => {
    if (alertFilter === "pending") return !alert.is_acknowledged;
    if (alertFilter === "acknowledged") return alert.is_acknowledged;
    return true;
  });

  const formatDate = (value) => {
    if (!value) return "--";

    return new Date(value).toLocaleString();
  };

  return (
    <div className="app-shell">

      {/* SIDEBAR */}

      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>

        <div className="brand">
          <img
            src={nexoraLogo}
            alt="NEXORA Smart Factory Solutions"
            className="brand-logo"
          />
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <nav
            className="sidebar-nav"
            onClick={() => setSidebarOpen(false)}
        >
          <a href="#overview" className="nav-link active">
            <Activity size={18} />
            Overview
          </a>

          <a href="#machines" className="nav-link">
            <Factory size={18} />
            Machines
          </a>

          <a href="#analytics" className="nav-link">
            <Zap size={18} />
            Energy Analytics
          </a>

          <a href="#forecast" className="nav-link">
            <TrendingUp size={18} />
            AI Predictions
          </a>

          <a href="#alerts" className="nav-link">
            <Bell size={18} />
            Alerts
            <span className="nav-count">{pendingCount}</span>
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot"></span>
            <div>
              <strong>System Online</strong>
              <small>Monitoring active</small>
            </div>
          </div>

          <div className="sidebar-footer">
            NEXORA INDUSTRIAL INTELLIGENCE
            <br />
            Version 1.0.0
          </div>
        </div>

      </aside>
        {sidebarOpen && (
          <div
            className="sidebar-backdrop"
            onClick={() => setSidebarOpen(false)}
          />
        )}
      {/* MAIN CONTENT */}

      <main className="dashboard-main">

        {/* TOP HEADER */}

        <header className="topbar">
          <button
            className="mobile-menu-toggle"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-label={sidebarOpen ? "Close navigation" : "Open navigation"}
            aria-expanded={sidebarOpen}
          >
            {sidebarOpen ? <X size={23} /> : <Menu size={23} />}
          </button>
          <div>
            <div className="breadcrumb">
              WORKSPACE / OVERVIEW
            </div>

            <h1>NEXORA Smart Factory</h1>

            <p>
              Monitor energy consumption and machine performance.
            </p>
          </div>

          <div className="topbar-right">

            <div className="live-indicator">
              <span className="status-dot"></span>
              LIVE MONITORING
            </div>

            <div className="last-updated">
              <Clock3 size={15} />
              Updated {lastUpdated.toLocaleTimeString()}
            </div>

          </div>

        </header>

        {error && (
          <div className="dashboard-error">
            <AlertTriangle size={18} />
            {error}
          </div>
        )}

        {/* KPI CARDS */}

        <section className="kpi-grid" id="overview">

          <div className="kpi-card">
            <div className="kpi-top">
              <span>Total Power Consumption</span>
              <div className="kpi-icon blue">
                <Zap size={21} />
              </div>
            </div>

            <h2>
              {summary.total_power_kw ?? "--"}
              <small> kW</small>
            </h2>

            <span className="kpi-description">
              Current factory power
            </span>
          </div>

          <div className="kpi-card">
            <div className="kpi-top">
              <span>Total Machines</span>
              <div className="kpi-icon purple">
                <Factory size={21} />
              </div>
            </div>

            <h2>{summary.machine_count ?? machines.length}</h2>

            <span className="kpi-description">
              Registered machines
            </span>
          </div>

          <div className="kpi-card">
            <div className="kpi-top">
              <span>Active Machines</span>
              <div className="kpi-icon green">
                <Activity size={21} />
              </div>
            </div>

            <h2>{activeMachines}</h2>

            <span className="kpi-description">
              Currently running
            </span>
          </div>

          <div className="kpi-card">
            <div className="kpi-top">
              <span>Pending Alerts</span>
              <div className="kpi-icon orange">
                <Bell size={21} />
              </div>
            </div>

            <h2>{pendingCount}</h2>

            <span className="kpi-description">
              Awaiting acknowledgement
            </span>
          </div>

        </section>

        {/* MACHINE MONITORING */}

        <section className="section-block" id="machines">

          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                INDUSTRIAL OPERATIONS
              </span>

              <h2>Machine Monitoring</h2>

              <p>Live machine telemetry and operating status.</p>
            </div>

            <div className="machine-selector">
              <label htmlFor="machineSelect">Machine</label>

              <select
                id="machineSelect"
                value={selectedMachineId}
                onChange={(e) => setSelectedMachineId(e.target.value)}
              >
                {machines.map((machine) => (
                  <option
                    key={machine.id}
                    value={String(machine.id)}
                  >
                    {machine.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="machine-grid">

            {machines.map((machine) => {
              const reading = energy.find(
                (item) => item.machine_id === machine.id
              );

              const isSelected =
                String(machine.id) === selectedMachineId;

              return (
                <div
                  className={`machine-card ${
                    isSelected ? "machine-selected" : ""
                  }`}
                  key={machine.id}
                  onClick={() =>
                    setSelectedMachineId(String(machine.id))
                  }
                >

                  <div className="machine-card-top">
                    <div className="machine-icon">
                      <Cpu size={23} />
                    </div>

                    <span className="machine-status">
                      <span className="status-dot"></span>
                      {machine.status}
                    </span>
                  </div>

                  <h3>{machine.name}</h3>

                  <p>{machine.department}</p>

                  <div className="machine-power">
                    <span>Current Power</span>
                    <strong>
                      {reading?.power_kw ?? "--"} kW
                    </strong>
                  </div>

                  <div className="machine-card-footer">
                    <span>
                      Voltage: {reading?.voltage ?? "--"} V
                    </span>

                    <span>
                      Current: {reading?.current ?? "--"} A
                    </span>
                  </div>

                </div>
              );
            })}

          </div>

        </section>

        {/* Machine Downtime & Availability */}
        <section className="dashboard-section">
          <div className="section-header">
            <div>
              <h2>Machine Downtime & Availability</h2>
              <p>Monitor machine stoppages and operating availability.</p>
            </div>
          </div>

          {downtimeError && (
            <p className="error-message">{downtimeError}</p>
          )}

          <div className="analytics-grid">
            <div className="analytics-card">
              <h3>Availability</h3>
              <h2>
                {availability
                  ? `${availability.availability_percentage}%`
                  : "--"}
              </h2>
              <p>Last 480 planned minutes</p>
            </div>

            <div className="analytics-card">
              <h3>Total Downtime</h3>
              <h2>
                {availability
                  ? `${availability.downtime_minutes} min`
                  : "--"}
              </h2>
              <p>Selected machine</p>
            </div>

            <div className="analytics-card">
              <h3>Total Stoppages</h3>
              <h2>
                {downtimeAnalytics.find(
                  (item) =>
                    item.machine_id === Number(selectedMachineId)
                )?.total_stoppages ?? 0}
              </h2>
              <p>Recorded stoppages</p>
            </div>

            <div className="analytics-card">
              <h3>Average Downtime</h3>
              <h2>
                {downtimeAnalytics.find(
                  (item) =>
                    item.machine_id === Number(selectedMachineId)
                )?.average_downtime_minutes ?? 0} min
              </h2>
              <p>Per stoppage</p>
            </div>
          </div>

          <div className="downtime-controls">
            <input
              type="text"
              placeholder="Enter downtime reason"
              value={downtimeReason}
              onChange={(e) => setDowntimeReason(e.target.value)}
              disabled={downtimeLoading}
            />

            {selectedMachine?.status === "Stopped" ? (
              <button
                onClick={handleEndDowntime}
                disabled={downtimeLoading}
              >
                {downtimeLoading ? "Processing..." : "Resume Machine"}
              </button>
            ) : (
              <button
                onClick={handleStartDowntime}
                disabled={downtimeLoading}
              >
                {downtimeLoading ? "Processing..." : "Stop Machine"}
              </button>
            )}
          </div>
        </section>

{/* DOWNTIME HISTORY & REASON ANALYSIS */}

<section className="section-block" id="downtime-history">

  <div className="section-heading">
    <div>
      <span className="section-eyebrow">
        OPERATIONAL ANALYTICS
      </span>

      <h2>Downtime History & Reason Analysis</h2>

      <p>
        Review machine stoppages and identify recurring downtime causes.
      </p>
    </div>
  </div>

  {/* Downtime Reason Analysis */}

  <div className="machine-analytics-grid">

    <div className="machine-analytics-card">

      <div className="analytics-card-header">
        <div>
          <span className="section-eyebrow">
            SELECTED MACHINE
          </span>

          <h3>Downtime Reasons</h3>
        </div>

        <div className="machine-analytics-icon">
          <AlertTriangle size={21} />
        </div>
      </div>

      {downtimeReasons.length > 0 ? (
        downtimeReasons.map(([reason, count]) => (
          <div className="analytics-metrics" key={reason}>
            <div>
              <span>{reason}</span>
              <strong>{count} stoppages</strong>
            </div>
          </div>
        ))
      ) : (
        <p className="loading-state">
          No downtime reasons recorded yet.
        </p>
      )}

    </div>

  </div>

          {/* Downtime History Table */}

          <div className="alert-panel">

            <div className="alert-toolbar">
              <div>
                <h3>Downtime Records</h3>

                <span>
                  {selectedDowntimeHistory.length} records for{" "}
                  {selectedMachine?.name || "selected machine"}
                </span>
              </div>
            </div>

            <div className="table-wrapper">

              <table className="modern-table">

                <thead>
                  <tr>
                    <th>Record ID</th>
                    <th>Reason</th>
                    <th>Start Time</th>
                    <th>End Time</th>
                    <th>Duration</th>
                    <th>Status</th>
                  </tr>
                </thead>

                <tbody>

                  {selectedDowntimeHistory.length > 0 ? (
                    selectedDowntimeHistory.map((record) => (

                      <tr key={record.id}>

                        <td>#{record.id}</td>

                        <td>{record.reason || "Unspecified"}</td>

                        <td>{formatDate(record.start_time)}</td>

                        <td>
                          {record.end_time
                            ? formatDate(record.end_time)
                            : "--"}
                        </td>

                        <td>
                          {record.duration_minutes != null
                            ? `${Number(record.duration_minutes).toFixed(2)} min`
                            : "Ongoing"}
                        </td>

                        <td>
                          <span
                            className={
                              record.end_time
                                ? "alert-acknowledged"
                                : "alert-pending"
                            }
                          >
                            {record.end_time ? "Completed" : "Active"}
                          </span>
                        </td>

                      </tr>

                    ))
                  ) : (

                    <tr>
                      <td colSpan="6" className="empty-state">
                        No downtime history available for this machine.
                      </td>
                    </tr>

                  )}

                </tbody>

              </table>

            </div>

          </div>

        </section>

        {/* MACHINE-WISE ENERGY ANALYTICS */}

        <section className="section-block" id="machine-comparison">

          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                MACHINE PERFORMANCE
              </span>
              <h2>Machine-wise Energy Analytics</h2>
              <p>Compare power consumption across monitored machines.</p>
            </div>
          </div>

          <div className="machine-analytics-grid">

            {machineAnalytics.map((machine) => (
              <div className="machine-analytics-card" key={machine.id}>

                <div className="analytics-card-header">
                  <div>
                    <span className="section-eyebrow">
                      {machine.department}
                    </span>
                    <h3>{machine.name}</h3>
                  </div>

                  <div className="machine-analytics-icon">
                    <Zap size={21} />
                  </div>
                </div>

                <div className="average-power">
                  <span>Average Power</span>
                  <strong>
                    {machine.readingCount
                      ? machine.averagePower.toFixed(2)
                      : "--"}
                    <small> kW</small>
                  </strong>
                </div>

                <div className="analytics-metrics">

                  <div>
                    <span>Highest</span>
                    <strong>
                      {machine.readingCount
                        ? `${machine.highestPower.toFixed(2)} kW`
                        : "--"}
                    </strong>
                  </div>

                  <div>
                    <span>Lowest</span>
                    <strong>
                      {machine.readingCount
                        ? `${machine.lowestPower.toFixed(2)} kW`
                        : "--"}
                    </strong>
                  </div>

                  <div>
                    <span>Total Energy</span>
                    <strong>
                      {machine.totalEnergy.toFixed(4)} kWh
                    </strong>
                  </div>

                </div>

                <div className="analytics-reading-count">
                  Based on {machine.readingCount} readings
                </div>

              </div>
            ))}

          </div>

          {highestConsumer && (
            <div className="highest-consumer-panel">
              <TrendingUp size={20} />
              <span>
                Higher average power consumption:
                <strong> {highestConsumer.name}</strong>
                {" "}({highestConsumer.averagePower.toFixed(2)} kW)
              </span>
            </div>
          )}

        </section>


        {/* ENERGY ANALYTICS */}

        <section className="section-block" id="analytics">

          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                ENERGY INTELLIGENCE
              </span>

              <h2>Power Consumption Analytics</h2>

              <p>
                Monitor recent energy readings from connected machines.
              </p>
            </div>

            <div className="chart-live-tag">
              <span className="status-dot"></span>
              LIVE DATA
            </div>
          </div>

          <div className="analytics-panel">
            <EnergyChart data={energy} />
          </div>

        </section>

        {/* AI ENERGY OPTIMIZATION RECOMMENDATIONS */}
        <section className="section-block" id="ai-recommendations">
          <div className="section-heading">
            <div>
              <span className="section-eyebrow">AI-POWERED INSIGHTS</span>
              <h2>Energy Optimization Recommendations</h2>
              <p>
                Actionable recommendations based on recent machine energy consumption.
              </p>
            </div>
          </div>

          {recommendationError ? (
            <p className="loading-state">{recommendationError}</p>
          ) : recommendations.length > 0 ? (
            <div className="machine-analytics-grid">
              {recommendations.map((item, index) => (
                <div className="machine-analytics-card" key={`${item.machine_id}-${index}`}>
                  <div className="analytics-card-header">
                    <div>
                      <span className="section-eyebrow">{item.category}</span>
                      <h3>{item.title}</h3>
                    </div>

                    <div className="machine-analytics-icon">
                      <Zap size={21} />
                    </div>
                  </div>

                  <div className="analytics-metrics">
                    <div>
                      <span>Machine</span>
                      <strong>{item.machine_name}</strong>
                    </div>
                    <div>
                      <span>Priority</span>
                      <strong>{item.priority}</strong>
                    </div>
                  </div>

                  <p>{item.description}</p>

                  <div className="recommendation-suggestion">
                    <strong>Suggested Action</strong>
                    <p>{item.suggestion}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="loading-state">No recommendations available yet.</p>
          )}
        </section>

        {/* AI FAILURE PREDICTION */}

        <section className="section-block" id="failure-predictions">

          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                PREDICTIVE MAINTENANCE
              </span>

              <h2>AI Machine Failure Prediction</h2>

              <p>
                Machine failure probability calculated from the latest sensor readings.
              </p>
            </div>

            <div className="ai-model-tag">
              <Activity size={15} />
              RANDOM FOREST CLASSIFIER
            </div>
          </div>

          {failurePredictionError && (
            <div className="dashboard-error">
              {failurePredictionError}
            </div>
          )}

          <div className="machine-analytics-grid">

            {failurePredictions.map((item) => {
              const prediction = item.prediction;
              const probability =
                prediction?.failure_probability_percent;

              const riskLevel =
                probability >= 40
                  ? "High"
                  : probability >= 20
                    ? "Medium"
                    : "Low";

              const riskClass = riskLevel.toLowerCase();

              return (
                <div className="machine-analytics-card" key={item.machine_id}>

                  <div className="analytics-card-header">
                    <div>
                      <span className="section-eyebrow">
                        MACHINE #{item.machine_id}
                      </span>
                      <h3>{item.machine_name}</h3>
                    </div>

                    <div className="machine-analytics-icon">
                      <Cpu size={21} />
                    </div>
                  </div>

                  {item.prediction_available ? (
                    <>
                      <div className="average-power">
                        <span>Failure Probability</span>
                        <strong>
                          {probability.toFixed(2)}
                          <small>%</small>
                        </strong>
                      </div>

                      <div className="analytics-metrics">
                        <div>
                          <span>Risk Level</span>
                          <strong className={`failure-risk-${riskClass}`}>
                            {riskLevel}
                          </strong>
                        </div>

                        <div>
                          <span>Prediction</span>
                          <strong>
                            {prediction.failure_predicted
                              ? "Failure"
                              : "No Failure"}
                          </strong>
                        </div>

                        <div>
                          <span>Machine Status</span>
                          <strong>{item.status}</strong>
                        </div>
                      </div>

                      <div className="analytics-reading-count">
                        Latest sensor reading:{" "}
                        {formatDate(item.sensor_reading.timestamp)}
                      </div>
                    </>
                  ) : (
                    <p className="error-message">
                      No sensor readings available for prediction.
                    </p>
                  )}

                </div>
              );
            })}

            {failurePredictions.length === 0 &&
              !failurePredictionError && (
                <p className="loading-state">
                  <RefreshCw size={18} />
                  Loading machine failure predictions...
                </p>
              )}

          </div>

        </section>


        {/* AI FORECAST */}

        <section className="section-block" id="forecast">

          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                MACHINE LEARNING
              </span>

              <h2>AI Energy Forecast</h2>

              <p>
                Random Forest energy prediction for the selected machine.
              </p>
            </div>

            <div className="ai-model-tag">
              <Activity size={15} />
              RANDOM FOREST
            </div>
          </div>

          {loadingPrediction && (
            <div className="loading-state">
              <RefreshCw size={18} />
              Generating energy prediction...
            </div>
          )}

          {predictionError && (
            <div className="dashboard-error">
              {predictionError}
            </div>
          )}

          {prediction && (
            <div className="forecast-panel">

              <div className="forecast-header">
                <div className="forecast-icon">
                  <Gauge size={24} />
                </div>

                <div>
                  <span>FORECAST FOR</span>
                  <h3>{prediction.machine_name}</h3>
                </div>
              </div>

              <div className="forecast-grid">

                <div className="forecast-metric">
                  <span>Latest Actual Power</span>
                  <strong>
                    {prediction.latest_actual_power_kw} kW
                  </strong>
                </div>

                <div className="forecast-metric">
                  <span>Predicted Power</span>
                  <strong>
                    {prediction.predicted_power_kw} kW
                  </strong>
                </div>

                <div className="forecast-metric">
                  <span>Power Difference</span>

                  <strong className={
                    powerDifference > 0
                      ? "power-increase"
                      : "power-decrease"
                  }>
                    {powerDifference > 0
                      ? <TrendingUp size={17} />
                      : <TrendingDown size={17} />
                    }

                    {powerDifference > 0 ? "+" : ""}
                    {powerDifference?.toFixed(2)} kW
                  </strong>
                </div>

              </div>

              <div className="forecast-footer">
                <Clock3 size={15} />

                Prediction time:
                {" "}
                {formatDate(prediction.prediction_for)}
              </div>

              <p className="forecast-message">
                {prediction.message}
              </p>

            </div>
          )}

        </section>

        {/* ALERT MANAGEMENT */}

        <section className="section-block" id="alerts">

          <div className="section-heading">
            <div>
              <span className="section-eyebrow">
                ANOMALY MANAGEMENT
              </span>

              <h2>Energy Alerts</h2>

              <p>
                Review and acknowledge detected energy anomalies.
              </p>
            </div>
          </div>

          <div className="alert-summary-grid">

            <div className="alert-summary-card">
              <Bell size={19} />
              <div>
                <span>Total Alerts</span>
                <strong>{alerts.length}</strong>
              </div>
            </div>

            <div className="alert-summary-card">
              <CheckCircle2 size={19} />
              <div>
                <span>Acknowledged</span>
                <strong>{acknowledgedCount}</strong>
              </div>
            </div>

            <div className="alert-summary-card">
              <AlertTriangle size={19} />
              <div>
                <span>Pending</span>
                <strong>{pendingCount}</strong>
              </div>
            </div>

          </div>

          <div className="alert-panel">

            <div className="alert-toolbar">

              <div>
                <h3>Alert History</h3>
                <span>
                  Showing {filteredAlerts.length} alerts
                </span>
              </div>

              <div className="alert-filters">

                {["all", "pending", "acknowledged"].map((filter) => (
                  <button
                    key={filter}
                    className={
                      alertFilter === filter ? "filter-active" : ""
                    }
                    onClick={() => setAlertFilter(filter)}
                  >
                    {filter.charAt(0).toUpperCase() + filter.slice(1)}
                  </button>
                ))}

              </div>

            </div>

            {alertError && (
              <div className="dashboard-error">
                {alertError}
              </div>
            )}

            {loadingAlerts && (
              <div className="loading-state">
                <RefreshCw size={17} />
                Loading alerts...
              </div>
            )}

            <div className="table-wrapper">

              <table className="modern-table">

                <thead>
                  <tr>
                    <th>Alert ID</th>
                    <th>Alert Type</th>
                    <th>Severity</th>
                    <th>Timestamp</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>

                  {filteredAlerts.length > 0 ? (
                    filteredAlerts.slice(0, 8).map((alert) => (

                      <tr key={alert.alert_id}>

                        <td>#{alert.alert_id}</td>

                        <td>{alert.alert_type}</td>

                        <td>
                          <span className="severity-badge">
                            {alert.severity}
                          </span>
                        </td>

                        <td>
                          {formatDate(alert.occurred_at)}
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
                          {!alert.is_acknowledged ? (

                            <button
                              className="acknowledge-button"
                              onClick={() =>
                                handleAcknowledge(alert.alert_id)
                              }
                              disabled={
                                acknowledgingId === alert.alert_id
                              }
                            >
                              {acknowledgingId === alert.alert_id
                                ? "Saving..."
                                : "Acknowledge"}
                            </button>

                          ) : (
                            <span className="reviewed-label">
                              Reviewed
                            </span>
                          )}
                        </td>

                      </tr>

                    ))
                  ) : (

                    <tr>
                      <td colSpan="6" className="empty-state">
                        No alerts found for this filter.
                      </td>
                    </tr>

                  )}

                </tbody>

              </table>

            </div>

            {filteredAlerts.length > 8 && (
              <div className="alert-footer">
                Showing 8 of {filteredAlerts.length} alerts.
                Use the filters to narrow the list.
              </div>
            )}

          </div>

        </section>

        {/* FOOTER */}

        <footer className="dashboard-footer">
          <span>NEXORA Smart Factory Solutions</span>

          <span>
            <Wifi size={14} />
            Monitoring telemetry
          </span>
        </footer>

      </main>

    </div>
  );
}

export default Dashboard;

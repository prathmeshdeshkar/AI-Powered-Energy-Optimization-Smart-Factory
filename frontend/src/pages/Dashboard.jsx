import EnergyChart from "../components/EnergyChart";
import { useEffect, useState } from "react";
import {
  getMachines,
  getEnergy,
  getEnergySummary,
} from "../services/api";

function Dashboard() {
  const [machines, setMachines] = useState([]);
  const [energy, setEnergy] = useState([]);
  const [summary, setSummary] = useState({});
  const [error, setError] = useState("");

  useEffect(() => {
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
      } catch {
        setError("Unable to connect to the backend API.");
      }
    };

    loadData();
    const interval = setInterval(loadData, 5000);

    return () => clearInterval(interval);
  }, []);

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
      
      <section className="panel">
        <EnergyChart data={energy} />
      </section>
      
      <section className="panel">
        <h2>Machine Energy Monitoring</h2>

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
              {energy.map((item) => {
                const machine = machines.find(
                  (m) => m.id === item.machine_id
                );

                return (
                  <tr key={item.machine_id}>
                    <td>{item.machine_name}</td>
                    <td>{machine?.department ?? "--"}</td>
                    <td>{item.voltage} V</td>
                    <td>{item.current} A</td>
                    <td>{item.power_kw} kW</td>
                    <td>
                      <span className="status">
                        {item.status}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

export default Dashboard;

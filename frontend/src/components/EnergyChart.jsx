
import { useEffect, useState } from "react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from "recharts";

function EnergyChart({ data = [] }) {
  const [readingCount, setReadingCount] = useState(12);

  useEffect(() => {
    const updateReadingCount = () => {
      if (window.innerWidth <= 600) {
        setReadingCount(5);
      } else if (window.innerWidth <= 1024) {
        setReadingCount(8);
      } else {
        setReadingCount(12);
      }
    };

    updateReadingCount();
    window.addEventListener("resize", updateReadingCount);

    return () => {
      window.removeEventListener("resize", updateReadingCount);
    };
  }, []);

  const getMachineReadings = (machineName) => {
    return data
      .filter(
        (item) =>
          item.machine_name?.toLowerCase() === machineName.toLowerCase()
      )
      .sort(
        (a, b) =>
          new Date(a.timestamp) - new Date(b.timestamp)
      )
      .slice(-readingCount);
  };

  const motorA = getMachineReadings("motor A");
  const motorB = getMachineReadings("motor B");

  const chartData = Array.from(
    { length: readingCount },
    (_, index) => ({
      reading: `R${index + 1}`,
      motorA: motorA[index]?.power_kw ?? null,
      motorB: motorB[index]?.power_kw ?? null
    })
  );

  return (
    <div className="chart-container">
      <h2>Machine Power Consumption</h2>

      <ResponsiveContainer width="100%" height="85%" minHeight={280}>
        <BarChart
          data={chartData}
          margin={{
            top: 20,
            right: 15,
            left: 0,
            bottom: 10
          }}
          barCategoryGap="20%"
          barGap={4}
        >
          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#334155"
          />

          <XAxis
            dataKey="reading"
            tick={{ fill: "#94a3b8", fontSize: 11 }}
            axisLine={{ stroke: "#475569" }}
            tickLine={false}
            interval="preserveStartEnd"
          />

          <YAxis
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            width={45}
            domain={[0, "auto"]}
          />

          <Tooltip
            contentStyle={{
              backgroundColor: "#1e293b",
              border: "1px solid #475569",
              borderRadius: "8px",
              color: "#f1f5f9"
            }}
            formatter={(value) => [
              `${Number(value).toFixed(2)} kW`,
              "Power"
            ]}
          />

          <Legend
            wrapperStyle={{
              color: "#cbd5e1",
              fontSize: "13px",
              paddingTop: "12px"
            }}
          />

          <Bar
            dataKey="motorA"
            name="Motor A"
            fill="#FB7185"
            radius={[4, 4, 0, 0]}
            maxBarSize={30}
          />

          <Bar
            dataKey="motorB"
            name="Motor B"
            fill="#2DD4BF"
            radius={[4, 4, 0, 0]}
            maxBarSize={30}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default EnergyChart;

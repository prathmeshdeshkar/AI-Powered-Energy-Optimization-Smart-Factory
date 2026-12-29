
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip
} from "recharts";

function EnergyChart({ data = [] }) {
  return (
    <div className="chart-container">
      <h2>Machine Power Consumption</h2>

      <ResponsiveContainer width="100%" height="100%" minHeight={260}>
        <BarChart
          data={data}
          margin={{
            top: 10,
            right: 10,
            left: -15,
            bottom: 10
          }}
        >
          <CartesianGrid
            strokeDasharray="3 3"
            stroke="#334155"
          />

          <XAxis
            dataKey="machine_name"
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={{ stroke: "#475569" }}
            tickLine={false}
          />

          <YAxis
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            width={55}
            label={{
              value: "Power (kW)",
              angle: -90,
              position: "insideLeft",
              fill: "#94a3b8",
              fontSize: 11
            }}
          />

          <Tooltip
            contentStyle={{
              backgroundColor: "#1e293b",
              border: "1px solid #334155",
              borderRadius: "8px",
              color: "#f1f5f9"
            }}
            formatter={(value) => [
              `${Number(value).toFixed(2)} kW`,
              "Power"
            ]}
          />

          <Bar
            dataKey="power_kw"
            fill="#38bdf8"
            radius={[6, 6, 0, 0]}
            maxBarSize={65}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default EnergyChart;

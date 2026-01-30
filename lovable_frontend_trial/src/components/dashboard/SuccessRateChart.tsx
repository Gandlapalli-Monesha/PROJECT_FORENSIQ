import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from "recharts";

const data = [
  { name: "Success", value: 87, color: "hsl(160, 84%, 39%)" },
  { name: "Failure", value: 13, color: "hsl(0, 84%, 50%)" },
];

export function SuccessRateChart() {
  return (
    <div className="bg-card rounded-xl border border-border p-5 h-full">
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-foreground">Success vs Failure Rate</h3>
        <p className="text-xs text-muted-foreground">Authentication outcomes</p>
      </div>
      
      <div className="h-[180px]">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={50}
              outerRadius={70}
              paddingAngle={2}
              dataKey="value"
              strokeWidth={0}
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(222, 47%, 8%)",
                border: "1px solid hsl(217, 33%, 18%)",
                borderRadius: "8px",
                fontSize: "12px",
              }}
              formatter={(value: number) => [`${value}%`, ""]}
            />
            <Legend
              verticalAlign="bottom"
              height={36}
              formatter={(value) => (
                <span style={{ color: "hsl(215, 20%, 55%)", fontSize: "11px" }}>{value}</span>
              )}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
      
      <div className="flex justify-center gap-6 mt-2">
        <div className="text-center">
          <p className="text-lg font-bold text-success">87%</p>
          <p className="text-xs text-muted-foreground">Success</p>
        </div>
        <div className="text-center">
          <p className="text-lg font-bold text-destructive">13%</p>
          <p className="text-xs text-muted-foreground">Failure</p>
        </div>
      </div>
    </div>
  );
}

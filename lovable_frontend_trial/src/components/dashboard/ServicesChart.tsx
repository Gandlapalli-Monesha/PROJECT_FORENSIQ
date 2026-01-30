import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";

const data = [
  { service: "sshd", attacks: 342, color: "hsl(0, 84%, 50%)" },
  { service: "sudo", attacks: 186, color: "hsl(0, 84%, 55%)" },
  { service: "login", attacks: 124, color: "hsl(0, 84%, 60%)" },
  { service: "httpd", attacks: 89, color: "hsl(0, 84%, 65%)" },
  { service: "mysql", attacks: 67, color: "hsl(0, 84%, 70%)" },
];

export function ServicesChart() {
  return (
    <div className="bg-card rounded-xl border border-border p-5">
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-foreground">Top Attacked Services</h3>
        <p className="text-xs text-muted-foreground">Authentication failures by service</p>
      </div>
      
      <div className="h-[200px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ top: 5, right: 5, left: 0, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="hsl(217, 33%, 18%)" horizontal={false} />
            <XAxis 
              type="number"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "hsl(215, 20%, 55%)", fontSize: 11 }}
            />
            <YAxis 
              type="category"
              dataKey="service"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "hsl(215, 20%, 55%)", fontSize: 11 }}
              width={50}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(222, 47%, 8%)",
                border: "1px solid hsl(217, 33%, 18%)",
                borderRadius: "8px",
                fontSize: "12px",
              }}
              labelStyle={{ color: "hsl(210, 40%, 96%)" }}
              formatter={(value: number) => [`${value} attacks`, "Count"]}
            />
            <Bar dataKey="attacks" radius={[0, 4, 4, 0]} barSize={20}>
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

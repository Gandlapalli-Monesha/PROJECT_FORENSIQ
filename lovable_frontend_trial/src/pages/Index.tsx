import { useState } from "react";
import { Shield, AlertTriangle, Wifi, CheckCircle } from "lucide-react";
import { Sidebar } from "@/components/dashboard/Sidebar";
import { Header } from "@/components/dashboard/Header";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { QueryInput } from "@/components/dashboard/QueryInput";
import { EventsChart } from "@/components/dashboard/EventsChart";
import { ServicesChart } from "@/components/dashboard/ServicesChart";
import { SuccessRateChart } from "@/components/dashboard/SuccessRateChart";
import { EventsTable } from "@/components/dashboard/EventsTable";
import { toast } from "sonner";

const Index = () => {
  const [activeNav, setActiveNav] = useState("dashboard");
  const [isQuerying, setIsQuerying] = useState(false);

  const handleQuery = async (query: string) => {
    setIsQuerying(true);
    // Simulate API call
    await new Promise((resolve) => setTimeout(resolve, 1500));
    setIsQuerying(false);
    toast.success("Query executed successfully", {
      description: `Found 24 matching events for: "${query}"`,
    });
  };

  return (
    <div className="min-h-screen bg-background">
      <Sidebar activeItem={activeNav} onNavigate={setActiveNav} />
      
      <main className="ml-56">
        <Header />
        
        <div className="p-6 space-y-6">
          {/* Metric Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <MetricCard
              title="Total Events"
              value="18,402"
              icon={Shield}
              trend={{ value: 12.5, isPositive: true }}
            />
            <MetricCard
              title="Auth Failures"
              value="1,294"
              icon={AlertTriangle}
              variant="danger"
              trend={{ value: 8.2, isPositive: false }}
            />
            <MetricCard
              title="Suspicious IPs"
              value="47"
              icon={Wifi}
              variant="warning"
              trend={{ value: 15.3, isPositive: false }}
            />
            <MetricCard
              title="Success Rate"
              value="92.3%"
              icon={CheckCircle}
              variant="success"
              trend={{ value: 2.1, isPositive: true }}
            />
          </div>

          {/* Natural Language Query */}
          <QueryInput onSubmit={handleQuery} isLoading={isQuerying} />

          {/* Charts Section */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            <div className="lg:col-span-2">
              <EventsChart />
            </div>
            <SuccessRateChart />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <ServicesChart />
            <div className="bg-card rounded-xl border border-border p-5">
              <div className="mb-4">
                <h3 className="text-sm font-semibold text-foreground">Threat Intelligence</h3>
                <p className="text-xs text-muted-foreground">Active threat indicators</p>
              </div>
              <div className="space-y-3">
                {[
                  { ip: "192.168.1.105", country: "Unknown", attempts: 156, severity: "Critical" },
                  { ip: "10.0.0.88", country: "Unknown", attempts: 89, severity: "High" },
                  { ip: "172.16.0.45", country: "Unknown", attempts: 45, severity: "Medium" },
                ].map((threat, index) => (
                  <div key={index} className="flex items-center justify-between p-3 rounded-lg bg-secondary/30 border border-border">
                    <div>
                      <p className="text-sm font-mono text-foreground">{threat.ip}</p>
                      <p className="text-xs text-muted-foreground">{threat.attempts} failed attempts</p>
                    </div>
                    <span className={`text-xs px-2 py-1 rounded-full font-medium ${
                      threat.severity === "Critical" 
                        ? "bg-destructive/20 text-destructive" 
                        : threat.severity === "High"
                        ? "bg-warning/20 text-warning"
                        : "bg-primary/20 text-primary"
                    }`}>
                      {threat.severity}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Events Table */}
          <EventsTable />
        </div>
      </main>
    </div>
  );
};

export default Index;

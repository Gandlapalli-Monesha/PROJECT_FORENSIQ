import { CheckCircle, XCircle, AlertTriangle } from "lucide-react";
import { cn } from "@/lib/utils";

interface SecurityEvent {
  id: string;
  timestamp: string;
  source: string;
  process: string;
  user: string;
  outcome: "success" | "failure" | "warning";
  message: string;
}

const mockEvents: SecurityEvent[] = [
  {
    id: "1",
    timestamp: "2025-01-29 14:32:15",
    source: "192.168.1.105",
    process: "sshd",
    user: "root",
    outcome: "failure",
    message: "Failed password for root from 192.168.1.105",
  },
  {
    id: "2",
    timestamp: "2025-01-29 14:31:42",
    source: "10.0.0.15",
    process: "sudo",
    user: "admin",
    outcome: "success",
    message: "Session opened for user admin",
  },
  {
    id: "3",
    timestamp: "2025-01-29 14:30:58",
    source: "192.168.1.200",
    process: "login",
    user: "guest",
    outcome: "failure",
    message: "Invalid user guest from 192.168.1.200",
  },
  {
    id: "4",
    timestamp: "2025-01-29 14:29:33",
    source: "10.0.0.22",
    process: "sshd",
    user: "developer",
    outcome: "success",
    message: "Accepted publickey for developer",
  },
  {
    id: "5",
    timestamp: "2025-01-29 14:28:17",
    source: "192.168.1.88",
    process: "httpd",
    user: "www-data",
    outcome: "warning",
    message: "Multiple failed attempts detected",
  },
];

const outcomeConfig = {
  success: {
    icon: CheckCircle,
    label: "Success",
    className: "text-success bg-success/10",
  },
  failure: {
    icon: XCircle,
    label: "Failure",
    className: "text-destructive bg-destructive/10",
  },
  warning: {
    icon: AlertTriangle,
    label: "Warning",
    className: "text-warning bg-warning/10",
  },
};

export function EventsTable() {
  return (
    <div className="bg-card rounded-xl border border-border overflow-hidden">
      <div className="p-5 border-b border-border flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-foreground">Recent Security Events</h3>
          <p className="text-xs text-muted-foreground">Latest authentication and access logs</p>
        </div>
        <button className="text-xs text-primary hover:text-primary/80 font-medium transition-colors">
          View All →
        </button>
      </div>
      
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-border bg-secondary/30">
              <th className="px-5 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Timestamp
              </th>
              <th className="px-5 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Source IP
              </th>
              <th className="px-5 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Process
              </th>
              <th className="px-5 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider">
                User
              </th>
              <th className="px-5 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Outcome
              </th>
              <th className="px-5 py-3 text-left text-xs font-medium text-muted-foreground uppercase tracking-wider">
                Message
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {mockEvents.map((event) => {
              const outcome = outcomeConfig[event.outcome];
              const Icon = outcome.icon;
              
              return (
                <tr key={event.id} className="hover:bg-secondary/20 transition-colors">
                  <td className="px-5 py-3 text-xs text-foreground font-mono">
                    {event.timestamp}
                  </td>
                  <td className="px-5 py-3 text-xs text-foreground font-mono">
                    {event.source}
                  </td>
                  <td className="px-5 py-3">
                    <span className="text-xs px-2 py-1 rounded bg-secondary text-foreground font-medium">
                      {event.process}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-xs text-foreground">
                    {event.user}
                  </td>
                  <td className="px-5 py-3">
                    <span className={cn(
                      "inline-flex items-center gap-1 text-xs px-2 py-1 rounded-full font-medium",
                      outcome.className
                    )}>
                      <Icon className="h-3 w-3" />
                      {outcome.label}
                    </span>
                  </td>
                  <td className="px-5 py-3 text-xs text-muted-foreground max-w-xs truncate">
                    {event.message}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}

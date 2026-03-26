import { Activity, AlertTriangle, CheckCircle2, Scan } from 'lucide-react';

interface StatsBarProps {
  totalScans: number;
  activeOutbreaks: number;
  diseasesToday: number;
  approvalRate: number;
}

export function StatsBar({ totalScans, activeOutbreaks, diseasesToday, approvalRate }: StatsBarProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
      <StatCard
        title="Total Scans"
        value={totalScans.toLocaleString()}
        icon={<Scan className="w-5 h-5 text-accent-secondary" />}
      />
      <StatCard
        title="Active Outbreaks"
        value={activeOutbreaks.toString()}
        icon={<AlertTriangle className="w-5 h-5 text-danger" />}
        alert={activeOutbreaks > 0}
      />
      <StatCard
        title="Diseases Detected (Today)"
        value={diseasesToday.toString()}
        icon={<Activity className="w-5 h-5 text-accent-primary" />}
      />
      <StatCard
        title="Expert Approval Rate"
        value={`${Math.round(approvalRate)}%`}
        icon={<CheckCircle2 className="w-5 h-5 text-success" />}
      />
    </div>
  );
}

function StatCard({ title, value, icon, alert }: { title: string; value: string; icon: React.ReactNode; alert?: boolean }) {
  return (
    <div className={`bg-surface border border-gray-800 rounded-lg p-4 flex items-center justify-between shadow-sm relative overflow-hidden ${alert ? 'animate-pulse-ring' : ''}`}>
      {alert && <div className="absolute top-0 left-0 w-1 h-full bg-danger"></div>}
      <div>
        <p className="text-sm font-medium text-gray-400 mb-1">{title}</p>
        <p className={`text-2xl font-bold ${alert ? 'text-danger' : 'text-text-primary'}`}>{value}</p>
      </div>
      <div className="p-3 bg-gray-900/50 rounded-full">
        {icon}
      </div>
    </div>
  );
}

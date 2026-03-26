import { useState, useMemo } from 'react';
import { Shield, Settings, Satellite } from 'lucide-react';
import { StatsBar } from './components/StatsBar';
import { LiveGrid } from './components/LiveGrid';
import type { DiagnosticRow } from './components/LiveGrid';
import { ClusterMap } from './components/ClusterMap';
import { ExpertPanel } from './components/ExpertPanel';
import { useRealtimeDiagnostics } from './hooks/useRealtimeDiagnostics';

// Mock outbreak data
const MOCK_CLUSTERS = [
  { id: 'c1', disease_name: 'Late_blight', center_lat: 18.5204, center_lon: 73.8567, case_count: 14, radius_meters: 5000 },
  { id: 'c2', disease_name: 'Bacterial_spot', center_lat: 28.6139, center_lon: 77.2090, case_count: 22, radius_meters: 3500 },
];

function App() {
  const { data: diagnostics, approveDiagnosis, rejectDiagnosis } = useRealtimeDiagnostics();
  const [selectedRow, setSelectedRow] = useState<DiagnosticRow | null>(null);

  // Derived stats
  const stats = useMemo(() => {
    const total = diagnostics.length;
    const today = diagnostics.filter(d => d.disease_prediction !== 'Healthy').length;
    const approved = diagnostics.filter(d => d.expert_approved || (!d.requires_review && d.confidence_score >= 0.7)).length;
    return {
      total,
      today,
      approvalRate: total > 0 ? (approved / total) * 100 : 0
    };
  }, [diagnostics]);

  return (
    <div className="min-h-screen bg-bg text-text-primary overflow-x-hidden pb-8">
      {/* Navbar */}
      <nav className="border-b border-gray-800 bg-surface/50 backdrop-blur sticky top-0 z-50">
        <div className="max-w-[1600px] mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="p-2 rounded bg-accent-primary/20 text-accent-secondary border border-accent-secondary/50">
              <Satellite className="w-5 h-5" />
            </div>
            <h1 className="text-xl font-bold tracking-tight">SentinelGrid <span className="text-gray-500 font-normal">Command Center</span></h1>
          </div>
          <div className="flex items-center gap-4">
            <span className="flex items-center text-sm font-medium text-success bg-success/10 px-3 py-1.5 rounded-full border border-success/20">
              <span className="w-2 h-2 rounded-full bg-success mr-2 animate-pulse"></span>
              System Online
            </span>
            <button className="p-2 text-gray-400 hover:text-white transition-colors">
              <Settings className="w-5 h-5" />
            </button>
            <div className="w-8 h-8 rounded-full bg-gray-800 flex items-center justify-center border border-gray-700">
              <Shield className="w-4 h-4 text-gray-400" />
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="max-w-[1600px] mx-auto px-6 mt-8">
        <StatsBar 
          totalScans={stats.total} 
          activeOutbreaks={MOCK_CLUSTERS.length} 
          diseasesToday={stats.today} 
          approvalRate={stats.approvalRate} 
        />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column: Grid & Map */}
          <div className="lg:col-span-2 flex flex-col gap-6">
            <div className="h-[400px]">
              <LiveGrid data={diagnostics} onRowClick={setSelectedRow} />
            </div>
            <div>
              <ClusterMap clusters={MOCK_CLUSTERS} />
            </div>
          </div>

          {/* Right Column: Expert Panel */}
          <div className="lg:col-span-1">
            <ExpertPanel 
              selectedRow={selectedRow} 
              onApprove={(id) => { approveDiagnosis(id); setSelectedRow(null); }} 
              onReject={(id) => { rejectDiagnosis(id); setSelectedRow(null); }} 
            />
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;

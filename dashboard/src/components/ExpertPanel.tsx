import { Check, X, ShieldAlert, Cpu } from 'lucide-react';
import type { DiagnosticRow } from './LiveGrid';

interface ExpertPanelProps {
  selectedRow: DiagnosticRow | null;
  onApprove: (id: string) => void;
  onReject: (id: string) => void;
}

export function ExpertPanel({ selectedRow, onApprove, onReject }: ExpertPanelProps) {
  if (!selectedRow) {
    return (
      <div className="bg-surface border border-gray-800 rounded-lg flex flex-col items-center justify-center p-8 text-center h-full min-h-[400px]">
        <div className="p-4 bg-gray-900 rounded-full mb-4">
          <ShieldAlert className="w-8 h-8 text-gray-500" />
        </div>
        <h3 className="text-xl font-semibold mb-2">Expert Validation Panel</h3>
        <p className="text-gray-400 text-sm max-w-xs">
          Select a pending diagnosis from the Live Grid to review AI heatmaps and approve treatments.
        </p>
      </div>
    );
  }

  const isLowConfidence = selectedRow.confidence_score < 0.7;

  return (
    <div className="bg-surface border border-gray-800 rounded-lg flex flex-col h-full min-h-[400px]">
      <div className="p-4 border-b border-gray-800 bg-gray-900/50">
        <h3 className="font-semibold flex items-center">
          <Cpu className="w-4 h-4 mr-2 text-accent-secondary" />
          Validation Case: {selectedRow.farmer_id.replace(/.\d{4}$/, 'XXXX')}
        </h3>
      </div>
      
      <div className="p-4 flex-1 flex flex-col overflow-y-auto">
        {/* Mock Heatmap Display */}
        <div className="relative w-full aspect-square bg-gray-900 rounded-lg border border-gray-800 mb-4 overflow-hidden group">
          <div className="absolute inset-0 flex items-center justify-center text-gray-600 font-mono text-sm z-0">
            [ XAI Heatmap Loading... ]
          </div>
          {/* Overlay scanning line effect */}
          <div className="absolute top-0 left-0 w-full h-1 bg-accent-secondary/50 shadow-[0_0_10px_rgba(0,212,255,0.8)] z-10 animate-scan"></div>
        </div>

        <div className="mb-6">
          <div className="flex justify-between items-end mb-2">
            <span className="text-sm text-gray-400">AI Prediction</span>
            <span className={`text-xl font-bold capitalize ${isLowConfidence ? 'text-danger' : 'text-success'}`}>
              {selectedRow.disease_prediction.replace('_', ' ')}
            </span>
          </div>
          <div className="w-full bg-gray-900 rounded-full h-2.5">
            <div 
              className={`h-2.5 rounded-full ${isLowConfidence ? 'bg-danger' : 'bg-success'}`} 
              style={{ width: `${selectedRow.confidence_score * 100}%` }}
            ></div>
          </div>
          <p className="text-right text-xs mt-1 text-gray-500">
            Confidence: {(selectedRow.confidence_score * 100).toFixed(1)}%
          </p>
        </div>

        <div className="mb-6 bg-gray-900/50 p-3 rounded border border-gray-800">
          <p className="text-xs text-gray-400 mb-1 font-semibold uppercase tracking-wider">Suggested Treatment (Organic)</p>
          <p className="text-sm text-gray-300">
            Apply Neem oil spray (10ml per liter). Ensure proper drainage and avoid overhead watering to reduce humidity around the plant base.
          </p>
        </div>

        <div className="mt-auto grid grid-cols-2 gap-3 pt-4 border-t border-gray-800">
          <button 
            onClick={() => onReject(selectedRow.id)}
            disabled={selectedRow.expert_approved}
            className="flex items-center justify-center py-2 px-4 rounded border border-danger/50 text-danger hover:bg-danger/10 transition-colors disabled:opacity-50"
          >
            <X className="w-4 h-4 mr-2" /> Reject
          </button>
          <button 
            onClick={() => onApprove(selectedRow.id)}
            disabled={selectedRow.expert_approved}
            className="flex items-center justify-center py-2 px-4 rounded bg-success/10 border border-success/50 text-success hover:bg-success/20 transition-colors disabled:opacity-50"
          >
            <Check className="w-4 h-4 mr-2" /> Approve
          </button>
        </div>
      </div>
    </div>
  );
}

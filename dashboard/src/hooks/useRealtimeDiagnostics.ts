import { useState, useEffect } from 'react';
import type { DiagnosticRow } from '../components/LiveGrid';
import { supabase } from '../lib/supabase';

// Mock data for initial presentation
const MOCK_DATA: DiagnosticRow[] = [
  {
    id: '1',
    farmer_id: '+919876543210',
    disease_prediction: 'Late_blight',
    confidence_score: 0.95,
    expert_approved: true,
    requires_review: false,
    created_at: new Date().toISOString()
  },
  {
    id: '2',
    farmer_id: '+918765432109',
    disease_prediction: 'Powdery_mildew',
    confidence_score: 0.45,
    expert_approved: false,
    requires_review: true,
    created_at: new Date(Date.now() - 1000 * 60 * 5).toISOString()
  },
  {
    id: '3',
    farmer_id: '+917654321098',
    disease_prediction: 'Healthy',
    confidence_score: 0.88,
    expert_approved: false,
    requires_review: false,
    created_at: new Date(Date.now() - 1000 * 60 * 15).toISOString()
  }
];

export function useRealtimeDiagnostics() {
  const [data, setData] = useState<DiagnosticRow[]>(MOCK_DATA);
  const [loading] = useState(false);

  useEffect(() => {
    // In a real scenario, we would fetch initial data from Supabase REST API here
    
    // Subscribe to realtime inserts
    const channel = supabase
      .channel('schema-db-changes')
      .on(
        'postgres_changes',
        {
          event: 'INSERT',
          schema: 'public',
          table: 'diagnostics',
        },
        (payload) => {
          setData((current) => [payload.new as DiagnosticRow, ...current]);
        }
      )
      .on(
        'postgres_changes',
        {
          event: 'UPDATE',
          schema: 'public',
          table: 'diagnostics',
        },
        (payload) => {
          setData((current) => 
            current.map(row => row.id === payload.new.id ? payload.new as DiagnosticRow : row)
          );
        }
      )
      .subscribe();

    return () => {
      supabase.removeChannel(channel);
    };
  }, []);

  const approveDiagnosis = async (id: string) => {
    // Optimistic update
    setData((current) => 
      current.map(row => row.id === id ? { ...row, expert_approved: true, requires_review: false } : row)
    );
    
    // In a real scenario, call Supabase API:
    // await supabase.from('diagnostics').update({ expert_approved: true }).eq('id', id);
  };

  const rejectDiagnosis = async (id: string) => {
     // Optimistic update
    setData((current) => 
      current.map(row => row.id === id ? { ...row, expert_approved: false, requires_review: false } : row)
    );
    // Real scenario update logic here
  };

  return { data, loading, approveDiagnosis, rejectDiagnosis };
}

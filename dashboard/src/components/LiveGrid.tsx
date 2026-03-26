import {
  createColumnHelper,
  flexRender,
  getCoreRowModel,
  useReactTable,
} from '@tanstack/react-table';
import { formatDistanceToNow } from 'date-fns';
import { BadgeAlert, CheckCircle, Clock } from 'lucide-react';

// Define the shape of our diagnostic data
export type DiagnosticRow = {
  id: string;
  farmer_id: string;
  disease_prediction: string;
  confidence_score: number;
  expert_approved: boolean;
  requires_review: boolean;
  created_at: string;
};

const columnHelper = createColumnHelper<DiagnosticRow>();

const columns = [
  columnHelper.accessor('farmer_id', {
    header: 'Farmer Phone',
    cell: (info) => <span className="font-mono text-gray-300">{info.getValue().replace(/.\d{4}$/, 'XXXX')}</span>,
  }),
  columnHelper.accessor('disease_prediction', {
    header: 'Prediction',
    cell: (info) => (
      <span className="capitalize font-medium text-text-primary">
        {info.getValue().replace('_', ' ')}
      </span>
    ),
  }),
  columnHelper.accessor('confidence_score', {
    header: 'AI Confidence',
    cell: (info) => {
      const score = info.getValue() * 100;
      let color = 'text-success';
      if (score < 40) color = 'text-danger';
      else if (score < 70) color = 'text-yellow-400';
      return <span className={`font-semibold ${color}`}>{score.toFixed(1)}%</span>;
    },
  }),
  columnHelper.accessor('expert_approved', {
    id: 'status',
    header: 'Status',
    cell: ({ row }) => {
      const { expert_approved, requires_review } = row.original;
      if (expert_approved) return <StatusBadge icon={<CheckCircle className="w-3 h-3" />} text="Approved" color="bg-success/20 text-success border-success/30" />;
      if (requires_review) return <StatusBadge icon={<BadgeAlert className="w-3 h-3" />} text="Needs Review" color="bg-danger/20 text-danger border-danger/30" />;
      return <StatusBadge text="Auto-Approved" color="bg-accent-primary/20 text-accent-secondary border-accent-secondary/30" />;
    },
  }),
  columnHelper.accessor('created_at', {
    header: 'Time',
    cell: (info) => (
      <div className="flex items-center text-gray-400 text-sm">
        <Clock className="w-3 h-3 mr-1" />
        {formatDistanceToNow(new Date(info.getValue()), { addSuffix: true })}
      </div>
    ),
  }),
];

function StatusBadge({ icon, text, color }: { icon?: React.ReactNode; text: string; color: string }) {
  return (
    <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-medium border ${color}`}>
      {icon && <span className="mr-1">{icon}</span>}
      {text}
    </span>
  );
}

interface LiveGridProps {
  data: DiagnosticRow[];
  onRowClick?: (row: DiagnosticRow) => void;
}

export function LiveGrid({ data, onRowClick }: LiveGridProps) {
  const table = useReactTable({
    data,
    columns,
    getCoreRowModel: getCoreRowModel(),
  });

  return (
    <div className="bg-surface border border-gray-800 rounded-lg overflow-hidden flex flex-col h-full">
      <div className="p-4 border-b border-gray-800 bg-gray-900/50 flex justify-between items-center">
        <h2 className="text-lg font-semibold flex items-center">
          <span className="w-2 h-2 rounded-full bg-accent-secondary animate-pulse mr-2"></span>
          Live Diagnostics Feed
        </h2>
        <span className="text-xs text-gray-500">{data.length} records</span>
      </div>
      <div className="overflow-auto flex-1">
        <table className="w-full text-left border-collapse">
          <thead className="bg-surface sticky top-0 z-10">
            {table.getHeaderGroups().map((headerGroup) => (
              <tr key={headerGroup.id} className="border-b border-gray-800">
                {headerGroup.headers.map((header) => (
                  <th key={header.id} className="px-4 py-3 text-xs uppercase tracking-wider text-gray-500 font-medium">
                    {flexRender(header.column.columnDef.header, header.getContext())}
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody className="divide-y divide-gray-800/50">
            {table.getRowModel().rows.map((row) => (
              <tr
                key={row.id}
                onClick={() => onRowClick?.(row.original)}
                className="hover:bg-gray-800/30 transition-colors cursor-pointer group"
              >
                {row.getVisibleCells().map((cell) => (
                  <td key={cell.id} className="px-4 py-3 whitespace-nowrap">
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </td>
                ))}
              </tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td colSpan={columns.length} className="px-4 py-8 text-center text-gray-500">
                  Waiting for diagnostic data...
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

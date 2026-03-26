// @ts-ignore
import Map, { Marker, Popup } from 'react-map-gl';
import 'mapbox-gl/dist/mapbox-gl.css';
import { useState } from 'react';
import { AlertCircle } from 'lucide-react';

const MAPBOX_TOKEN = import.meta.env.VITE_MAPBOX_TOKEN || "pk.eyJ1IjoibW9jay11c2VyIiwiYSI6ImNsaml4bHdsZjBnbjYzanFxeDlsMHFkMHoifQ.mock-token";

interface OutbreakCluster {
  id: string;
  disease_name: string;
  center_lat: number;
  center_lon: number;
  case_count: number;
  radius_meters: number;
}

interface ClusterMapProps {
  clusters: OutbreakCluster[];
}

export function ClusterMap({ clusters }: ClusterMapProps) {
  const [popupInfo, setPopupInfo] = useState<OutbreakCluster | null>(null);

  return (
    <div className="bg-surface border border-gray-800 rounded-lg overflow-hidden h-[400px] flex flex-col relative w-full">
      <div className="absolute top-4 left-4 z-10 bg-surface/90 backdrop-blur border border-gray-800 rounded px-3 py-2 shadow-lg">
        <h3 className="text-sm font-semibold flex items-center">
          <AlertCircle className="w-4 h-4 text-danger mr-1" />
          Outbreak Radar
        </h3>
      </div>
      <Map
        initialViewState={{
          longitude: 78.9629, // Center of India
          latitude: 20.5937,
          zoom: 4
        }}
        mapStyle="mapbox://styles/mapbox/dark-v11"
        mapboxAccessToken={MAPBOX_TOKEN}
        style={{ width: '100%', height: '100%' }}
      >
        {clusters.map((cluster) => (
          <Marker
            key={cluster.id}
            longitude={cluster.center_lon}
            latitude={cluster.center_lat}
            anchor="bottom"
            onClick={(e: any) => {
              e.originalEvent.stopPropagation();
              setPopupInfo(cluster);
            }}
          >
            <div className="relative flex items-center justify-center cursor-pointer">
              <div className="absolute w-8 h-8 bg-danger/40 rounded-full animate-ping"></div>
              <div className="relative w-4 h-4 bg-danger rounded-full border-2 border-surface shadow-[0_0_10px_rgba(255,51,102,0.8)]"></div>
            </div>
          </Marker>
        ))}

        {popupInfo && (
          <Popup
            anchor="top"
            longitude={popupInfo.center_lon}
            latitude={popupInfo.center_lat}
            onClose={() => setPopupInfo(null)}
            closeButton={false}
            className="dark-popup"
            maxWidth="300px"
          >
            <div className="bg-surface p-3 rounded shadow-xl border border-danger/30 text-text-primary">
              <h4 className="font-bold text-danger capitalize mb-1">{popupInfo.disease_name.replace('_', ' ')}</h4>
              <p className="text-sm text-gray-300">
                <span className="font-semibold text-white">{popupInfo.case_count}</span> cases reported within {popupInfo.radius_meters / 1000}km radius.
              </p>
              <button className="mt-2 w-full bg-danger/20 hover:bg-danger/30 text-danger text-xs font-semibold py-1 rounded transition-colors">
                Notify Officer
              </button>
            </div>
          </Popup>
        )}
      </Map>
    </div>
  );
}

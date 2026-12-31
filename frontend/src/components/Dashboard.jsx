import {
  Activity,
  Bike,
  Bus,
  Car,
  Gauge,
  Signal,
  Timer,
  Truck,
} from "lucide-react";
import { useEffect, useState } from "react";

import SignalCard from "./SignalCard.jsx";
import StatsCard from "./StatsCard.jsx";
import VideoFeed from "./VideoFeed.jsx";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000";

const DEFAULT_STATS = {
  vehicle_count: 0,
  cars: 0,
  buses: 0,
  trucks: 0,
  bikes: 0,
  current_detections: 0,
  density: 0,
  signal_status: "GREEN",
  signal_duration: 30,
  frames_processed: 0,
};

export default function Dashboard() {
  const [stats, setStats] = useState(DEFAULT_STATS);
  const [connectionError, setConnectionError] = useState("");

  useEffect(() => {
    let isMounted = true;

    async function fetchStats() {
      try {
        const response = await fetch(`${API_BASE}/get_stats`);
        if (!response.ok) {
          throw new Error(`Backend returned ${response.status}`);
        }

        const data = await response.json();
        if (isMounted) {
          setStats({ ...DEFAULT_STATS, ...data });
          setConnectionError("");
        }
      } catch (error) {
        if (isMounted) {
          setConnectionError("Backend connection unavailable");
        }
      }
    }

    fetchStats();
    const intervalId = window.setInterval(fetchStats, 1000);

    return () => {
      isMounted = false;
      window.clearInterval(intervalId);
    };
  }, []);

  return (
    <main className="min-h-screen bg-surface text-slate-100">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6 px-4 py-6 sm:px-6 lg:px-8">
        <header className="flex flex-col gap-4 border-b border-white/10 pb-5 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-normal text-accent">
              Adaptive Traffic Operations
            </p>
            <h1 className="mt-2 text-3xl font-semibold tracking-normal text-white">
              AI-Based Adaptive Traffic Management System
            </h1>
          </div>

          <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-panel px-4 py-3 text-sm text-slate-300 shadow-soft">
            <Activity className="h-4 w-4 text-accent" aria-hidden="true" />
            {connectionError || "Processing traffic.mp4"}
          </div>
        </header>

        <VideoFeed stats={stats} />

        <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <StatsCard
            icon={Car}
            label="Total Vehicles"
            value={stats.vehicle_count}
            detail="Counted once at the virtual line"
          />
          <StatsCard
            icon={Car}
            label="Cars"
            value={stats.cars}
            detail="Cars counted"
            tone="sky"
          />
          <StatsCard
            icon={Bus}
            label="Buses"
            value={stats.buses}
            detail="Buses counted"
            tone="amber"
          />
          <StatsCard
            icon={Truck}
            label="Trucks"
            value={stats.trucks}
            detail="Trucks counted"
            tone="violet"
          />
          <StatsCard
            icon={Bike}
            label="Bikes"
            value={stats.bikes}
            detail="Motorcycles and bicycles"
            tone="teal"
          />
          <StatsCard
            icon={Gauge}
            label="Density"
            value={`${stats.density}%`}
            detail={`${stats.current_detections} vehicles currently visible`}
            tone={stats.density >= 70 ? "red" : "sky"}
          />
          <StatsCard
            icon={Timer}
            label="Frames Processed"
            value={stats.frames_processed}
            detail="Backend OpenCV frames analyzed"
            tone="teal"
          />
          <SignalCard
            icon={Signal}
            status={stats.signal_status}
            duration={stats.signal_duration}
          />
        </section>
      </div>
    </main>
  );
}

import { Loader2, Video, VideoOff } from "lucide-react";
import { useMemo, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:5000";

export default function VideoFeed({ stats }) {
  const [isLoading, setIsLoading] = useState(true);
  const [hasError, setHasError] = useState(false);
  const streamUrl = useMemo(() => `${API_BASE}/video_feed`, []);
  const isActive = !isLoading && !hasError;

  return (
    <section
      className={`overflow-hidden rounded-lg border bg-panel shadow-soft ${
        hasError
          ? "border-red-400/70"
          : isActive
            ? "border-emerald-400/70"
            : "border-white/10"
      }`}
    >
      <div className="flex flex-col gap-3 border-b border-white/10 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-2 text-sm font-semibold text-white">
          <Video className="h-4 w-4 text-accent" aria-hidden="true" />
          Live Traffic Analysis
        </div>

        <span
          className={`w-fit rounded-full px-3 py-1 text-xs font-semibold ${
            hasError
              ? "bg-red-400/15 text-red-200"
              : isActive
                ? "bg-emerald-400/15 text-emerald-200"
                : "bg-amber-400/15 text-amber-200"
          }`}
        >
          {hasError ? "Disconnected" : isActive ? "Stream Active" : "Connecting"}
        </span>
      </div>

      <div className="relative aspect-video bg-slate-950">
        <img
          src={streamUrl}
          alt="Processed traffic video with YOLO bounding boxes"
          className={`h-full w-full object-contain ${isLoading || hasError ? "opacity-25" : "opacity-100"}`}
          onLoad={() => {
            setIsLoading(false);
            setHasError(false);
          }}
          onError={() => {
            setIsLoading(false);
            setHasError(true);
          }}
        />

        <div className="pointer-events-none absolute left-4 top-4 grid gap-2 text-sm font-semibold text-white sm:grid-cols-3">
          <span className="rounded bg-slate-950/80 px-3 py-2 ring-1 ring-white/10">
            Vehicles: {stats.vehicle_count}
          </span>
          <span className="rounded bg-slate-950/80 px-3 py-2 ring-1 ring-white/10">
            Density: {stats.density}%
          </span>
          <span className="rounded bg-slate-950/80 px-3 py-2 ring-1 ring-white/10">
            Signal: {stats.signal_status}
          </span>
        </div>

        {isLoading ? (
          <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 text-slate-300">
            <Loader2 className="h-8 w-8 animate-spin text-accent" aria-hidden="true" />
            <span className="text-sm font-medium">Starting video stream</span>
          </div>
        ) : null}

        {hasError ? (
          <div className="absolute inset-0 flex flex-col items-center justify-center gap-3 text-red-200">
            <VideoOff className="h-9 w-9" aria-hidden="true" />
            <span className="text-sm font-medium">Backend video stream unavailable</span>
          </div>
        ) : null}
      </div>
    </section>
  );
}

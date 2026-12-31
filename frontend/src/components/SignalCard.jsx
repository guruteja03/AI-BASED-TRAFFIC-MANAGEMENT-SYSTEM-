export default function SignalCard({ icon: Icon, status, duration }) {
  const isGreen = status === "GREEN";

  return (
    <article className="min-h-36 rounded-lg border border-white/10 bg-panel p-4 shadow-soft">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-slate-300">Signal Status</p>
          <p
            className={`mt-2 text-3xl font-semibold tracking-normal ${
              isGreen ? "text-emerald-200" : "text-red-200"
            }`}
          >
            {status}
          </p>
        </div>
        {Icon ? (
          <div
            className={`shrink-0 rounded-lg p-2 ring-1 ${
              isGreen
                ? "bg-emerald-400/12 text-emerald-200 ring-emerald-300/20"
                : "bg-red-400/12 text-red-200 ring-red-300/20"
            }`}
          >
            <Icon className="h-5 w-5" aria-hidden="true" />
          </div>
        ) : null}
      </div>

      <p className="mt-3 text-sm text-slate-400">
        Green duration: {duration} seconds
      </p>
    </article>
  );
}

export default function StatsCard({ icon: Icon, label, value, tone = "teal", detail }) {
  const toneClass =
    {
      amber: "bg-amber-400/12 text-amber-200 ring-amber-300/20",
      red: "bg-red-400/12 text-red-200 ring-red-300/20",
      sky: "bg-sky-400/12 text-sky-200 ring-sky-300/20",
      teal: "bg-teal-400/12 text-teal-200 ring-teal-300/20",
      violet: "bg-violet-400/12 text-violet-200 ring-violet-300/20",
    }[tone] || "bg-teal-400/12 text-teal-200 ring-teal-300/20";

  return (
    <article className="min-h-36 rounded-lg border border-white/10 bg-panel p-4 shadow-soft">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-sm font-medium text-slate-300">{label}</p>
          <p className="mt-2 text-3xl font-semibold tracking-normal text-white">
            {value}
          </p>
        </div>
        {Icon ? (
          <div className={`shrink-0 rounded-lg p-2 ring-1 ${toneClass}`}>
            <Icon className="h-5 w-5" aria-hidden="true" />
          </div>
        ) : null}
      </div>
      {detail ? <p className="mt-3 text-sm text-slate-400">{detail}</p> : null}
    </article>
  );
}

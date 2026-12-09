export function StatCard({
  label,
  value,
  tone = "neutral",
  caption,
}: {
  label: string;
  value: string;
  tone?: "neutral" | "positive" | "negative" | "caution";
  caption?: string;
}) {
  const toneClass = {
    neutral: "text-fg",
    positive: "text-signal-green",
    negative: "text-signal-red",
    caution: "text-signal-amber",
  }[tone];

  return (
    <div className="panel px-4 py-3">
      <p className="text-[11px] uppercase tracking-wide text-fg-muted">{label}</p>
      <p className={`mono-tabular mt-1 text-xl font-medium ${toneClass}`}>{value}</p>
      {caption && <p className="mt-1 text-xs text-fg-faint">{caption}</p>}
    </div>
  );
}

"use client";
import { useState, useRef } from "react";
import { useMarketStore } from "@/store/marketStore";
import { generateBriefing, getAudioUrl } from "@/lib/api";
import { Mic, Play, Pause, Volume2, Loader2, Radio } from "lucide-react";
import { clsx } from "clsx";

export default function BriefingPanel() {
  const { latestBriefing, setBriefing, watchlist } = useMarketStore();
  const [loading, setLoading] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  async function handleGenerate() {
    setLoading(true);
    setError(null);
    try {
      const briefing = await generateBriefing(watchlist.slice(0, 6));
      setBriefing(briefing);
    } catch {
      setError("Failed to generate briefing. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  function handlePlayPause() {
    if (!latestBriefing?.audio_url) return;
    if (!audioRef.current) {
      audioRef.current = new Audio(
        latestBriefing.audio_available && latestBriefing.id
          ? getAudioUrl(latestBriefing.id)
          : latestBriefing.audio_url
      );
      audioRef.current.onended = () => setPlaying(false);
    }
    if (playing) {
      audioRef.current.pause();
      setPlaying(false);
    } else {
      audioRef.current.play().then(() => setPlaying(true)).catch(() => setError("Audio playback failed."));
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--border)]">
        <div className="flex items-center gap-2">
          <Radio size={14} className="text-[var(--orange)]" />
          <h2 className="text-xs font-semibold text-[var(--muted)] uppercase tracking-widest">
            Market Briefing
          </h2>
        </div>

        <button
          onClick={handleGenerate}
          disabled={loading}
          className={clsx(
            "flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-semibold transition-all",
            loading
              ? "bg-[var(--border)] text-[var(--muted)] cursor-not-allowed"
              : "bg-[var(--orange)] text-black hover:brightness-110"
          )}
        >
          {loading ? (
            <Loader2 size={11} className="animate-spin" />
          ) : (
            <Mic size={11} />
          )}
          {loading ? "Generating..." : "Generate"}
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {error && (
          <p className="text-xs text-[var(--red)] bg-red-900/20 rounded px-3 py-2 mb-3">{error}</p>
        )}

        {!latestBriefing && !loading && (
          <div className="flex flex-col items-center justify-center h-full gap-3 text-center">
            <Volume2 size={32} className="text-[var(--border)]" />
            <p className="text-[var(--muted)] text-sm">
              Click <span className="text-[var(--orange)]">Generate</span> for a<br />
              60-second spoken market briefing
            </p>
          </div>
        )}

        {loading && (
          <div className="flex flex-col items-center justify-center h-full gap-3">
            <div className="flex gap-1">
              {[0, 1, 2, 3].map((i) => (
                <div
                  key={i}
                  className="w-1.5 bg-[var(--orange)] rounded-full"
                  style={{
                    height: "24px",
                    animation: `pulse 1s ease-in-out ${i * 0.15}s infinite alternate`,
                  }}
                />
              ))}
            </div>
            <p className="text-xs text-[var(--muted)]">Analyzing markets + generating speech...</p>
          </div>
        )}

        {latestBriefing && !loading && (
          <div className="space-y-4">
            {/* Title + meta */}
            <div>
              <p className="text-sm font-semibold text-[var(--white)]">{latestBriefing.title}</p>
              <p className="text-xs text-[var(--muted)] mt-0.5">
                Symbols: {latestBriefing.symbols} •{" "}
                {latestBriefing.duration_seconds
                  ? `~${latestBriefing.duration_seconds}s`
                  : ""}
              </p>
            </div>

            {/* Audio player */}
            {latestBriefing.audio_available && latestBriefing.id && (
              <div className="flex items-center gap-3 bg-[var(--surface-2)] rounded-lg px-4 py-3 border border-[var(--border)]">
                <button
                  onClick={handlePlayPause}
                  className={clsx(
                    "w-8 h-8 rounded-full flex items-center justify-center transition-all",
                    playing
                      ? "bg-[var(--orange)] text-black"
                      : "bg-[var(--border)] text-[var(--white)] hover:bg-[var(--orange)] hover:text-black"
                  )}
                >
                  {playing ? <Pause size={14} /> : <Play size={14} />}
                </button>
                <div className="flex-1">
                  <div className="h-1 bg-[var(--border)] rounded-full">
                    <div
                      className={clsx(
                        "h-full rounded-full bg-[var(--orange)] transition-all",
                        playing ? "w-1/3" : "w-0"
                      )}
                    />
                  </div>
                </div>
                <Volume2 size={13} className="text-[var(--muted)]" />
              </div>
            )}

            {/* Script */}
            <div className="bg-[var(--surface-2)] rounded-lg p-4 border border-[var(--border)]">
              <p className="text-xs text-[10px] text-[var(--muted)] uppercase tracking-wider mb-2">Script</p>
              <p className="text-xs text-[var(--white)] leading-relaxed">{latestBriefing.script}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

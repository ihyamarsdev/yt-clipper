"use client";

import {useState} from "react";
import Link from "next/link";
import {authService} from "../services/auth";

export default function DashboardPage() {
  const [url, setUrl] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!url) return;

    setIsGenerating(true);
    // TODO: Implement clip generation API call
    setTimeout(() => {
      setIsGenerating(false);
      setUrl("");
    }, 2000);
  };

  return (
    <>
      {/* Welcome Banner & Credit Balance */}
      <section className="mb-12 relative overflow-hidden rounded-3xl p-10 bg-gradient-to-br from-surface-container-low to-surface-container-lowest border border-outline/10">
        <div className="absolute top-0 right-0 w-1/3 h-full bg-primary/5 blur-[120px] pointer-events-none" />
        <div className="relative z-10 flex flex-col md:flex-row md:items-end justify-between gap-8">
          <div>
            <h2 className="font-headline text-5xl font-bold tracking-tight mb-4">
              Welcome back!
            </h2>
            <p className="text-on-surface-variant text-lg max-w-lg leading-relaxed">
              Your AI engine is primed. You have{" "}
              <span className="text-primary font-bold">120 credits</span>{" "}
              remaining for this month's viral generation cycle.
            </p>
          </div>
          <div className="flex gap-4">
            <div className="px-6 py-4 bg-surface-container-highest/40 backdrop-blur-md rounded-2xl border border-outline/10">
              <p className="text-[10px] uppercase tracking-widest text-on-surface-variant mb-1 font-label">
                Status
              </p>
              <div className="flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-primary animate-pulse" />
                <span className="text-sm font-bold">AI Active</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Quick Action Bento Grid Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
        {/* URL Input (Large) */}
        <div className="lg:col-span-2 glass-card rounded-3xl p-8 border border-outline/10 flex flex-col justify-center">
          <h3 className="font-headline text-xl mb-6">Capture Viral Moments</h3>
          <form
            onSubmit={handleGenerate}
            className="flex flex-col md:flex-row gap-4"
          >
            <div className="flex-1 relative">
              <span className="material-symbols-outlined absolute left-4 top-1/2 -translate-y-1/2 text-on-surface-variant">
                link
              </span>
              <input
                className="w-full bg-surface-container-low border-none rounded-xl py-4 pl-12 pr-4 focus:ring-2 focus:ring-primary/50 text-base placeholder:text-outline"
                placeholder="Paste YouTube URL here..."
                type="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                required
              />
            </div>
            <button
              type="submit"
              disabled={isGenerating}
              className="bg-primary text-on-primary font-headline font-bold px-8 py-4 rounded-xl hover:scale-105 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
            >
              <span className="material-symbols-outlined">auto_awesome</span>
              {isGenerating ? "Processing..." : "Generate Clips"}
            </button>
          </form>
        </div>

        {/* Stats Summary Cards (Stacked/Grouped) */}
        <div className="grid grid-cols-1 gap-4">
          <div className="bg-surface-container-low p-6 rounded-2xl border border-outline/5 flex items-center justify-between">
            <div>
              <p className="text-[10px] uppercase tracking-widest text-on-surface-variant mb-1">
                Videos Processed
              </p>
              <p className="text-3xl font-headline font-bold">45</p>
            </div>
            <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center">
              <span className="material-symbols-outlined text-primary">
                video_library
              </span>
            </div>
          </div>
          <div className="bg-surface-container-low p-6 rounded-2xl border border-outline/5 flex items-center justify-between">
            <div>
              <p className="text-[10px] uppercase tracking-widest text-on-surface-variant mb-1">
                Total Clips
              </p>
              <p className="text-3xl font-headline font-bold">230</p>
            </div>
            <div className="h-12 w-12 rounded-full bg-secondary/10 flex items-center justify-center">
              <span className="material-symbols-outlined text-secondary">
                content_cut
              </span>
            </div>
          </div>
          <div className="bg-primary p-6 rounded-2xl border border-primary/20 flex items-center justify-between text-on-primary-container">
            <div>
              <p className="text-[10px] uppercase tracking-widest opacity-70 mb-1">
                Viral Score Avg
              </p>
              <p className="text-3xl font-headline font-bold">88%</p>
            </div>
            <div className="h-12 w-12 rounded-full bg-on-primary-container/10 flex items-center justify-center">
              <span className="material-symbols-outlined">trending_up</span>
            </div>
          </div>
        </div>
      </div>

      {/* Secondary Section: Queue & Recent Content */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-12">
        {/* Active Processing Queue */}
        <div className="xl:col-span-5">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-headline text-2xl font-bold">Active Queue</h3>
            <Link
              className="text-primary text-sm font-bold hover:underline"
              href="/queue"
            >
              View All
            </Link>
          </div>
          <div className="space-y-4">
            {/* Item 1 */}
            <div className="bg-surface-container-low/50 border border-outline/10 rounded-2xl p-5">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h4 className="font-bold text-sm mb-1">
                    Podcast Episode #42: Future of AI
                  </h4>
                  <p className="text-xs text-on-surface-variant">
                    Transcription phase...
                  </p>
                </div>
                <span className="text-xs font-mono text-primary bg-primary/10 px-2 py-1 rounded">
                  45%
                </span>
              </div>
              <div className="w-full h-1.5 bg-surface-container-highest rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary rounded-full"
                  style={{width: "45%"}}
                />
              </div>
            </div>
            {/* Item 2 */}
            <div className="bg-surface-container-low/50 border border-outline/10 rounded-2xl p-5">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h4 className="font-bold text-sm mb-1">
                    Keynote: Modern Architecture
                  </h4>
                  <p className="text-xs text-on-surface-variant">
                    Smart Cropping...
                  </p>
                </div>
                <span className="text-xs font-mono text-secondary bg-secondary/10 px-2 py-1 rounded">
                  12%
                </span>
              </div>
              <div className="w-full h-1.5 bg-surface-container-highest rounded-full overflow-hidden">
                <div
                  className="h-full bg-secondary rounded-full"
                  style={{width: "12%"}}
                />
              </div>
            </div>
          </div>
        </div>

        {/* Recent Clips Grid */}
        <div className="xl:col-span-7">
          <div className="flex items-center justify-between mb-6">
            <h3 className="font-headline text-2xl font-bold">Recent Clips</h3>
            <div className="flex gap-2">
              <button className="p-2 bg-surface-container-low rounded-lg hover:bg-surface-container-high transition-colors">
                <span className="material-symbols-outlined text-sm">
                  grid_view
                </span>
              </button>
              <button className="p-2 bg-surface-container-low rounded-lg hover:bg-surface-container-high transition-colors">
                <span className="material-symbols-outlined text-sm">list</span>
              </button>
            </div>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
            {/* Clip Card 1 */}
            <div className="group relative bg-surface-container-low rounded-2xl overflow-hidden border border-outline/10 hover:scale-[1.02] transition-all duration-300">
              <div className="aspect-video relative overflow-hidden bg-surface-container-highest">
                <div className="absolute inset-0 bg-gradient-to-br from-primary/20 to-secondary/20" />
                <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent" />
                <span className="absolute bottom-3 right-3 bg-black/60 backdrop-blur-md px-2 py-1 rounded text-[10px] font-bold">
                  00:58
                </span>
                <div className="absolute top-3 left-3 px-2 py-1 rounded bg-primary text-on-primary-container text-[10px] font-bold flex items-center gap-1">
                  <span
                    className="material-symbols-outlined text-[12px]"
                    style={{fontVariationSettings: "'FILL' 1"}}
                  >
                    bolt
                  </span>{" "}
                  94% Viral
                </div>
              </div>
              <div className="p-4">
                <h4 className="font-bold text-sm truncate mb-1">
                  AI Revolution in Medicine
                </h4>
                <div className="flex items-center justify-between text-[10px] text-on-surface-variant uppercase tracking-wider">
                  <span>Oct 24, 2023</span>
                  <span>Project: MedTech</span>
                </div>
              </div>
            </div>
            {/* Clip Card 2 */}
            <div className="group relative bg-surface-container-low rounded-2xl overflow-hidden border border-outline/10 hover:scale-[1.02] transition-all duration-300">
              <div className="aspect-video relative overflow-hidden bg-surface-container-highest">
                <div className="absolute inset-0 bg-gradient-to-br from-secondary/20 to-tertiary/20" />
                <div className="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent" />
                <span className="absolute bottom-3 right-3 bg-black/60 backdrop-blur-md px-2 py-1 rounded text-[10px] font-bold">
                  01:12
                </span>
                <div className="absolute top-3 left-3 px-2 py-1 rounded bg-primary text-on-primary-container text-[10px] font-bold flex items-center gap-1">
                  <span
                    className="material-symbols-outlined text-[12px]"
                    style={{fontVariationSettings: "'FILL' 1"}}
                  >
                    bolt
                  </span>{" "}
                  89% Viral
                </div>
              </div>
              <div className="p-4">
                <h4 className="font-bold text-sm truncate mb-1">
                  Sustainable Energy Breakthrough
                </h4>
                <div className="flex items-center justify-between text-[10px] text-on-surface-variant uppercase tracking-wider">
                  <span>Oct 23, 2023</span>
                  <span>Project: GreenFuture</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

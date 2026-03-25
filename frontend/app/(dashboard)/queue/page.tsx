"use client";

export default function QueuePage() {
  return (
    <>
      {/* Page Header */}
      <section className="flex justify-between items-end mb-12">
        <div className="space-y-2">
          <h2 className="text-5xl font-bold font-headline tracking-tighter text-on-surface">
            Active Queue
          </h2>
          <p className="text-on-surface-variant max-w-md">
            Monitoring intelligence-driven processing for viral content
            generation.
          </p>
        </div>
        <div className="flex items-center gap-6 glass-card px-6 py-4 rounded-xl border border-outline/10">
          <div className="flex flex-col items-end">
            <span className="font-headline text-[0.6875rem] tracking-widest uppercase text-on-surface-variant">
              Auto-Resume
            </span>
            <span className="text-xs text-primary font-bold">
              System Active
            </span>
          </div>
          <button className="relative inline-flex h-6 w-11 items-center rounded-full bg-primary/20">
            <span className="translate-x-6 inline-block h-4 w-4 transform rounded-full bg-primary transition" />
          </button>
        </div>
      </section>

      {/* Jobs Bento Grid */}
      <section className="grid grid-cols-1 xl:grid-cols-3 gap-8">
        {/* Active Job 1 (Priority) */}
        <div className="xl:col-span-2 glass-card rounded-lg overflow-hidden group hover:scale-[1.01] transition-transform duration-500 border border-outline/10">
          <div className="flex flex-col md:flex-row h-full">
            <div className="relative w-full md:w-80 h-48 md:h-auto overflow-hidden bg-surface-container-high">
              <div className="absolute inset-0 bg-gradient-to-r from-background/80 to-transparent" />
              <div className="absolute bottom-4 left-4 bg-surface-container-lowest/80 backdrop-blur-md px-3 py-1 rounded text-[0.6875rem] font-bold tracking-wider text-primary">
                04:22
              </div>
            </div>
            <div className="flex-1 p-8 flex flex-col justify-between space-y-6">
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="font-headline text-xl font-bold text-on-surface mb-1">
                    Modern Architecture Tour: Brutalism Reborn
                  </h3>
                  <p className="text-xs text-on-surface-variant flex items-center gap-2">
                    <span className="material-symbols-outlined text-sm">
                      link
                    </span>
                    youtube.com/watch?v=dQw4w9WgXcQ
                  </p>
                </div>
                <div className="bg-primary/10 text-primary px-3 py-1 rounded-full text-[0.6875rem] font-bold uppercase tracking-widest">
                  Processing
                </div>
              </div>
              <div className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="font-bold text-on-surface">
                    Smart Cropping
                  </span>
                  <span className="text-on-surface-variant">74% Complete</span>
                </div>
                <div className="h-2 w-full bg-surface-container-highest rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-primary to-secondary rounded-full shadow-[0_0_12px_rgba(208,188,255,0.4)]"
                    style={{width: "74%"}}
                  />
                </div>
              </div>
              <div className="flex items-center justify-between pt-4 border-t border-outline/15">
                <div className="flex gap-8">
                  <div>
                    <p className="text-[0.625rem] uppercase tracking-widest text-on-surface-variant mb-1">
                      Time Remaining
                    </p>
                    <p className="text-sm font-headline font-bold">~ 2m 14s</p>
                  </div>
                  <div>
                    <p className="text-[0.625rem] uppercase tracking-widest text-on-surface-variant mb-1">
                      Viral Potential
                    </p>
                    <p className="text-sm font-headline font-bold text-secondary">
                      High (88%)
                    </p>
                  </div>
                </div>
                <button className="flex items-center gap-2 text-error hover:bg-error/10 px-4 py-2 rounded-lg transition-colors text-sm font-bold">
                  <span className="material-symbols-outlined text-lg">
                    cancel
                  </span>
                  Cancel
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* Stats/Summary Card */}
        <div className="bg-surface-container-low rounded-lg p-8 flex flex-col justify-between border border-outline/10">
          <div className="space-y-6">
            <h4 className="font-headline text-lg font-bold">Queue Insights</h4>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-surface-container-high p-4 rounded-lg">
                <span className="material-symbols-outlined text-primary mb-2">
                  view_in_ar
                </span>
                <p className="text-2xl font-headline font-bold">12</p>
                <p className="text-[0.6875rem] text-on-surface-variant uppercase tracking-wide">
                  Jobs Queued
                </p>
              </div>
              <div className="bg-surface-container-high p-4 rounded-lg">
                <span className="material-symbols-outlined text-secondary mb-2">
                  speed
                </span>
                <p className="text-2xl font-headline font-bold">1.4x</p>
                <p className="text-[0.6875rem] text-on-surface-variant uppercase tracking-wide">
                  Avg Speed
                </p>
              </div>
            </div>
          </div>
          <div className="mt-8 bg-primary/5 p-4 rounded-xl border border-primary/10">
            <div className="flex items-center gap-3 mb-2">
              <span className="material-symbols-outlined text-primary text-xl">
                auto_awesome
              </span>
              <span className="text-sm font-bold text-primary">
                AI Optimization
              </span>
            </div>
            <p className="text-xs text-on-surface-variant leading-relaxed">
              System is currently prioritizing landscape-to-vertical conversions
              for YouTube Shorts.
            </p>
          </div>
        </div>

        {/* Job 2 */}
        <div className="glass-card rounded-lg p-6 space-y-6 border border-outline/10 hover:bg-surface-container-high/40 transition-colors">
          <div className="flex gap-4">
            <div className="h-20 w-32 bg-surface-container-high rounded shadow-lg flex items-center justify-center">
              <span className="material-symbols-outlined text-primary/50">
                movie
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <h5 className="font-bold text-sm text-on-surface truncate">
                Full Stack Dev Roadmap 2024
              </h5>
              <div className="mt-2 inline-flex items-center gap-2 px-2 py-0.5 rounded bg-surface-container-highest text-[10px] text-on-surface-variant font-bold uppercase tracking-widest">
                Transcribing
              </div>
            </div>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between text-[0.6875rem]">
              <span className="text-on-surface-variant">
                42% • Analyzing Audio
              </span>
              <span className="text-on-surface-variant">Est. 5m</span>
            </div>
            <div className="h-1.5 w-full bg-surface-container-highest rounded-full overflow-hidden">
              <div className="h-full bg-primary w-[42%] rounded-full opacity-80" />
            </div>
          </div>
          <button className="w-full text-center text-xs font-bold text-outline hover:text-error transition-colors pt-2 border-t border-outline/10">
            Stop Processing
          </button>
        </div>

        {/* Job 3 */}
        <div className="glass-card rounded-lg p-6 space-y-6 border border-outline/10 hover:bg-surface-container-high/40 transition-colors">
          <div className="flex gap-4">
            <div className="h-20 w-32 bg-surface-container-high rounded shadow-lg flex items-center justify-center">
              <span className="material-symbols-outlined text-primary/50">
                movie
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <h5 className="font-bold text-sm text-on-surface truncate">
                Cyberpunk 2077: Phantom Liberty Clips
              </h5>
              <div className="mt-2 inline-flex items-center gap-2 px-2 py-0.5 rounded bg-surface-container-highest text-[10px] text-on-surface-variant font-bold uppercase tracking-widest">
                Detecting Highlights
              </div>
            </div>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between text-[0.6875rem]">
              <span className="text-on-surface-variant">
                12% • Scoping Peaks
              </span>
              <span className="text-on-surface-variant">Est. 12m</span>
            </div>
            <div className="h-1.5 w-full bg-surface-container-highest rounded-full overflow-hidden">
              <div className="h-full bg-primary w-[12%] rounded-full opacity-80" />
            </div>
          </div>
          <button className="w-full text-center text-xs font-bold text-outline hover:text-error transition-colors pt-2 border-t border-outline/10">
            Stop Processing
          </button>
        </div>

        {/* Job 4 (Paused) */}
        <div className="bg-surface-container-lowest/50 rounded-lg p-6 space-y-6 border border-outline/5 group opacity-70">
          <div className="flex gap-4">
            <div className="h-20 w-32 bg-surface-container-high rounded shadow-lg flex items-center justify-center grayscale">
              <span className="material-symbols-outlined text-outline">
                movie
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <h5 className="font-bold text-sm text-on-surface truncate">
                Macro Economics Masterclass
              </h5>
              <div className="mt-2 inline-flex items-center gap-2 px-2 py-0.5 rounded bg-surface-variant text-[10px] text-outline font-bold uppercase tracking-widest">
                Paused
              </div>
            </div>
          </div>
          <div className="flex items-center justify-between pt-2 border-t border-outline/10">
            <p className="text-[0.625rem] text-on-surface-variant uppercase tracking-widest">
              Waiting for resources
            </p>
            <button className="material-symbols-outlined text-primary hover:scale-110 transition-transform">
              play_circle
            </button>
          </div>
        </div>
      </section>

      {/* Bottom Spacer */}
      <div className="h-20" />

      {/* Global Floating Action */}
      <button className="fixed bottom-10 right-10 h-16 w-16 bg-primary rounded-full shadow-[0_0_30px_rgba(208,188,255,0.4)] flex items-center justify-center text-on-primary group hover:scale-110 transition-all duration-300 z-50">
        <span className="material-symbols-outlined text-3xl">add</span>
        <span className="absolute right-20 bg-surface-container-highest px-4 py-2 rounded-lg text-xs font-bold opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap pointer-events-none border border-outline/20">
          Add Video to Queue
        </span>
      </button>
    </>
  );
}

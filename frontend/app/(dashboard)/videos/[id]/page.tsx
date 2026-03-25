"use client";

import Link from "next/link";

export default function VideoEditorPage() {
  return (
    <>
      {/* Breadcrumbs */}
      <nav className="flex items-center gap-2 mb-8 text-on-surface-variant/60 font-headline uppercase text-[0.6875rem] tracking-widest">
        <Link className="hover:text-primary" href="/videos">
          Video Management
        </Link>
        <span className="material-symbols-outlined text-xs">chevron_right</span>
        <span className="text-on-surface">Modern Architecture Trends 2024</span>
      </nav>

      <div className="grid grid-cols-12 gap-8">
        {/* Left Column: Video Player & Timeline */}
        <div className="col-span-12 xl:col-span-8 space-y-8">
          {/* Video Player Container */}
          <section className="relative aspect-video bg-surface-container-lowest rounded-xl overflow-hidden shadow-2xl group">
            <div className="absolute inset-0 bg-gradient-to-br from-surface-container to-surface-container-high" />
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="material-symbols-outlined text-8xl text-primary/30">
                movie
              </span>
            </div>
            {/* Safe Zone Overlay (Vertical Video) */}
            <div className="absolute inset-y-0 left-1/2 -translate-x-1/2 w-[31.25%] border-x border-primary/20 bg-primary/5 pointer-events-none flex flex-col justify-between items-center py-4">
              <span className="text-[0.625rem] text-primary/40 font-headline uppercase">
                9:16 Safe Zone
              </span>
            </div>
            {/* Player Controls Overlay */}
            <div className="absolute inset-0 flex flex-col justify-end p-6 bg-gradient-to-t from-black/80 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300">
              <div className="flex items-center justify-between w-full">
                <div className="flex items-center gap-4">
                  <button className="text-on-surface hover:text-primary transition-colors">
                    <span className="material-symbols-outlined text-3xl">
                      play_arrow
                    </span>
                  </button>
                  <button className="text-on-surface hover:text-primary transition-colors">
                    <span className="material-symbols-outlined">skip_next</span>
                  </button>
                  <div className="text-sm font-label text-on-surface/80">
                    02:45 / 12:00
                  </div>
                </div>
                <div className="flex items-center gap-4">
                  <button className="text-on-surface hover:text-primary transition-colors">
                    <span className="material-symbols-outlined">
                      aspect_ratio
                    </span>
                  </button>
                  <button className="text-on-surface hover:text-primary transition-colors">
                    <span className="material-symbols-outlined">settings</span>
                  </button>
                  <button className="text-on-surface hover:text-primary transition-colors">
                    <span className="material-symbols-outlined">
                      fullscreen
                    </span>
                  </button>
                </div>
              </div>
            </div>
          </section>

          {/* Timeline Editor */}
          <section className="bg-surface-container-low rounded-xl p-6 relative">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-headline text-on-surface uppercase text-xs tracking-widest">
                Sequence Timeline
              </h3>
              <div className="flex gap-2">
                <button className="px-3 py-1 bg-surface-container-highest rounded-lg text-xs hover:bg-primary/20 transition-colors">
                  Zoom In
                </button>
                <button className="px-3 py-1 bg-surface-container-highest rounded-lg text-xs hover:bg-primary/20 transition-colors">
                  Zoom Out
                </button>
              </div>
            </div>

            {/* Main Track */}
            <div className="relative h-24 bg-surface-container-highest rounded-lg mb-4 overflow-hidden">
              {/* Waveform Mockup */}
              <div className="absolute inset-0 flex items-end gap-[2px] px-2 py-4">
                {Array.from({length: 40}).map((_, i) => (
                  <div
                    key={i}
                    className="waveform-bar flex-1"
                    style={{
                      height: `${20 + Math.sin(i * 0.5) * 40 + Math.random() * 30}%`,
                      backgroundColor:
                        i >= 15 && i <= 25 ? "#d0bcff" : "#d0bcff",
                      opacity: i >= 15 && i <= 25 ? 1 : 0.3,
                    }}
                  />
                ))}
              </div>
              {/* Range Selector */}
              <div
                className="absolute top-0 left-[20%] right-[50%] bottom-0 bg-primary/10 border-x-4 border-primary z-10"
                style={{borderLeftWidth: "2px", borderRightWidth: "2px"}}
              >
                <div className="absolute inset-y-0 left-0 w-1 bg-primary -translate-x-1/2 flex items-center justify-center">
                  <div className="w-4 h-8 bg-primary rounded-l-md cursor-ew-resize flex items-center justify-center">
                    <span className="material-symbols-outlined text-on-primary text-xs">
                      drag_indicator
                    </span>
                  </div>
                </div>
                <div className="absolute inset-y-0 right-0 w-1 bg-primary translate-x-1/2 flex items-center justify-center">
                  <div className="w-4 h-8 bg-primary rounded-r-md cursor-ew-resize flex items-center justify-center">
                    <span className="material-symbols-outlined text-on-primary text-xs">
                      drag_indicator
                    </span>
                  </div>
                </div>
              </div>
              {/* Current Time Indicator */}
              <div className="absolute inset-y-0 left-[35%] w-[2px] bg-secondary z-20">
                <div className="absolute top-0 -translate-x-1/2 w-3 h-3 bg-secondary rotate-45" />
              </div>
            </div>
            <div className="flex justify-between text-[0.625rem] font-label text-on-surface-variant tracking-tighter">
              <span>00:00</span>
              <span>02:00</span>
              <span>04:00</span>
              <span>06:00</span>
              <span>08:00</span>
              <span>10:00</span>
              <span>12:00</span>
            </div>
          </section>
        </div>

        {/* Right Column: AI Clips & Subtitles */}
        <div className="col-span-12 xl:col-span-4 space-y-8">
          {/* AI Clips Sidebar */}
          <section className="glass-panel rounded-xl p-6 border border-white/5">
            <div className="flex items-center justify-between mb-6">
              <h2 className="font-headline text-lg uppercase tracking-tight">
                AI Viral Hits
              </h2>
              <span className="px-3 py-1 bg-primary-container text-on-primary-container rounded-full text-[0.625rem] font-bold uppercase tracking-widest">
                Pro Detected
              </span>
            </div>
            <div className="space-y-4 max-h-[480px] overflow-y-auto pr-2">
              {/* Clip Card 1 */}
              <div className="group bg-surface-container-highest p-3 rounded-xl hover:scale-102 transition-transform duration-400">
                <div className="relative rounded-lg overflow-hidden mb-3 aspect-video bg-surface-container">
                  <div className="absolute bottom-2 right-2 bg-black/60 px-2 py-0.5 rounded text-[0.625rem] font-label">
                    0:45
                  </div>
                  <div className="absolute top-2 left-2 bg-primary text-on-primary px-2 py-0.5 rounded-full text-[0.625rem] font-bold">
                    94% Viral
                  </div>
                </div>
                <h4 className="font-headline text-sm mb-3">
                  The Future of Minimalism
                </h4>
                <div className="flex gap-2">
                  <button className="flex-1 bg-surface-container-low text-[0.625rem] font-headline uppercase tracking-widest py-2 rounded-lg hover:bg-primary hover:text-on-primary transition-all">
                    Edit Subtitles
                  </button>
                  <button className="p-2 bg-surface-container-low rounded-lg hover:text-secondary">
                    <span className="material-symbols-outlined text-sm">
                      download
                    </span>
                  </button>
                  <button className="p-2 bg-surface-container-low rounded-lg hover:text-primary">
                    <span className="material-symbols-outlined text-sm">
                      share
                    </span>
                  </button>
                </div>
              </div>

              {/* Clip Card 2 */}
              <div className="group bg-surface-container-low p-3 rounded-xl opacity-80 hover:opacity-100">
                <div className="relative rounded-lg overflow-hidden mb-3 aspect-video bg-surface-container">
                  <div className="absolute bottom-2 right-2 bg-black/60 px-2 py-0.5 rounded text-[0.625rem] font-label">
                    0:32
                  </div>
                  <div className="absolute top-2 left-2 bg-primary/40 text-on-primary px-2 py-0.5 rounded-full text-[0.625rem] font-bold">
                    88% Viral
                  </div>
                </div>
                <h4 className="font-headline text-sm mb-3">
                  Wooden Textures & Lighting
                </h4>
                <div className="flex gap-2">
                  <button className="flex-1 bg-surface-container-highest text-[0.625rem] font-headline uppercase tracking-widest py-2 rounded-lg hover:bg-primary transition-all">
                    Edit Subtitles
                  </button>
                  <button className="p-2 bg-surface-container-highest rounded-lg hover:text-secondary">
                    <span className="material-symbols-outlined text-sm">
                      download
                    </span>
                  </button>
                  <button className="p-2 bg-surface-container-highest rounded-lg hover:text-primary">
                    <span className="material-symbols-outlined text-sm">
                      share
                    </span>
                  </button>
                </div>
              </div>

              {/* Clip Card 3 */}
              <div className="group bg-surface-container-low p-3 rounded-xl opacity-80 hover:opacity-100">
                <div className="relative rounded-lg overflow-hidden mb-3 aspect-video bg-surface-container">
                  <div className="absolute bottom-2 right-2 bg-black/60 px-2 py-0.5 rounded text-[0.625rem] font-label">
                    1:15
                  </div>
                  <div className="absolute top-2 left-2 bg-primary/40 text-on-primary px-2 py-0.5 rounded-full text-[0.625rem] font-bold">
                    82% Viral
                  </div>
                </div>
                <h4 className="font-headline text-sm mb-3">
                  Sustainable Living Paradigms
                </h4>
                <div className="flex gap-2">
                  <button className="flex-1 bg-surface-container-highest text-[0.625rem] font-headline uppercase tracking-widest py-2 rounded-lg hover:bg-primary transition-all">
                    Edit Subtitles
                  </button>
                  <button className="p-2 bg-surface-container-highest rounded-lg hover:text-secondary">
                    <span className="material-symbols-outlined text-sm">
                      download
                    </span>
                  </button>
                  <button className="p-2 bg-surface-container-highest rounded-lg hover:text-primary">
                    <span className="material-symbols-outlined text-sm">
                      share
                    </span>
                  </button>
                </div>
              </div>
            </div>
          </section>

          {/* Subtitle Editor Panel */}
          <section className="glass-panel rounded-xl p-6 border border-white/5">
            <div className="flex items-center justify-between mb-6">
              <h2 className="font-headline text-lg uppercase tracking-tight">
                Transcript
              </h2>
              <button className="text-primary text-xs font-bold uppercase tracking-widest">
                Apply Style
              </button>
            </div>
            <div className="space-y-6 max-h-[300px] overflow-y-auto pr-2">
              <div className="flex gap-4">
                <span className="text-[0.625rem] font-label text-primary pt-1">
                  00:45
                </span>
                <p className="text-sm text-on-surface/80 leading-relaxed border-b border-white/5 pb-2 cursor-pointer hover:text-on-surface">
                  Minimalism isn't about what you lack, it's about making space
                  for what truly matters.
                </p>
              </div>
              <div className="flex gap-4">
                <span className="text-[0.625rem] font-label text-on-surface-variant pt-1">
                  00:52
                </span>
                <p className="text-sm text-on-surface/80 leading-relaxed border-b border-white/5 pb-2 cursor-pointer hover:text-on-surface">
                  In 2024, architecture is shifting towards organic materials
                  and invisible tech integration.
                </p>
              </div>
              <div className="flex gap-4">
                <span className="text-[0.625rem] font-label text-on-surface-variant pt-1">
                  01:04
                </span>
                <p className="text-sm text-on-surface/80 leading-relaxed border-b border-white/5 pb-2 cursor-pointer hover:text-on-surface">
                  Notice how the glass panels here merge the living room with
                  the outdoor garden seamlessly.
                </p>
              </div>
            </div>
            <div className="mt-6 pt-6 border-t border-white/5">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-[0.625rem] font-headline uppercase tracking-widest text-on-surface-variant">
                    Caption Style
                  </label>
                  <select className="w-full bg-surface-container-low border-none rounded-lg text-xs text-on-surface focus:ring-primary">
                    <option>Viral Bold</option>
                    <option>Elegant Script</option>
                    <option>Technical Mono</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <label className="text-[0.625rem] font-headline uppercase tracking-widest text-on-surface-variant">
                    Color Theme
                  </label>
                  <div className="flex gap-2">
                    <button className="w-6 h-6 rounded-full bg-primary" />
                    <button className="w-6 h-6 rounded-full bg-secondary" />
                    <button className="w-6 h-6 rounded-full bg-tertiary" />
                    <button className="w-6 h-6 rounded-full bg-white" />
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
    </>
  );
}

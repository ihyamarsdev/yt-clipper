"use client";

export default function SettingsPage() {
  return (
    <>
      <header className="mb-12">
        <h2 className="font-headline text-5xl font-bold tracking-tight text-on-surface">
          Settings
        </h2>
        <p className="text-on-surface-variant mt-4 max-w-2xl text-lg">
          Configure your digital workspace and AI integration parameters to
          optimize your creative workflow.
        </p>
      </header>

      <div className="grid grid-cols-12 gap-8">
        {/* Profile Section */}
        <section className="col-span-12 lg:col-span-8 space-y-8">
          {/* Account Profile */}
          <div className="bg-surface-container-low p-8 rounded-xl relative overflow-hidden group">
            <div className="absolute top-0 right-0 w-64 h-64 bg-primary/5 rounded-full blur-3xl -mr-20 -mt-20 group-hover:bg-primary/10 transition-colors" />
            <h3 className="font-headline text-xl mb-8 flex items-center gap-3">
              <span className="material-symbols-outlined text-primary">
                person
              </span>
              Account Profile
            </h3>
            <div className="flex flex-col md:flex-row items-center gap-10">
              <div className="relative">
                <div className="w-32 h-32 rounded-xl bg-surface-container-high flex items-center justify-center ring-4 ring-surface-container-high shadow-2xl">
                  <span className="material-symbols-outlined text-4xl text-primary">
                    person
                  </span>
                </div>
                <button className="absolute -bottom-2 -right-2 bg-primary text-on-primary p-2 rounded-lg shadow-xl hover:scale-110 transition-transform">
                  <span className="material-symbols-outlined text-sm">
                    edit
                  </span>
                </button>
              </div>
              <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-6 w-full">
                <div className="space-y-2">
                  <label className="font-label text-[0.6875rem] uppercase tracking-wider text-on-surface-variant">
                    Full Name
                  </label>
                  <input
                    className="w-full bg-surface-container-high border-none rounded-lg px-4 py-3 focus:ring-1 ring-primary/40 text-sm"
                    type="text"
                    defaultValue="Alex Rivera"
                  />
                </div>
                <div className="space-y-2">
                  <label className="font-label text-[0.6875rem] uppercase tracking-wider text-on-surface-variant">
                    Email Address
                  </label>
                  <input
                    className="w-full bg-surface-container-high border-none rounded-lg px-4 py-3 focus:ring-1 ring-primary/40 text-sm"
                    type="email"
                    defaultValue="alex@kinetic.ai"
                  />
                </div>
                <div className="md:col-span-2 space-y-2">
                  <label className="font-label text-[0.6875rem] uppercase tracking-wider text-on-surface-variant">
                    Professional Bio
                  </label>
                  <textarea
                    className="w-full bg-surface-container-high border-none rounded-lg px-4 py-3 focus:ring-1 ring-primary/40 text-sm h-24 resize-none"
                    defaultValue="Digital curator specialized in high-performance video content for social platforms."
                  />
                </div>
              </div>
            </div>
          </div>

          {/* API Integrations */}
          <div className="bg-surface-container-low p-8 rounded-xl relative overflow-hidden">
            <h3 className="font-headline text-xl mb-8 flex items-center gap-3">
              <span className="material-symbols-outlined text-primary">
                api
              </span>
              Intelligence Hub (API)
            </h3>
            <div className="space-y-6">
              {/* OpenAI */}
              <div className="p-6 bg-surface-container-lowest rounded-xl border border-outline/10">
                <div className="flex justify-between items-center mb-4">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded bg-primary flex items-center justify-center">
                      <span
                        className="material-symbols-outlined text-on-primary text-lg"
                        style={{fontVariationSettings: "'FILL' 1"}}
                      >
                        bolt
                      </span>
                    </div>
                    <span className="font-semibold text-sm">
                      OpenAI API Key
                    </span>
                  </div>
                  <span className="px-3 py-1 bg-primary-container/20 text-primary text-[10px] font-bold rounded-full uppercase tracking-tighter">
                    Active
                  </span>
                </div>
                <div className="relative">
                  <input
                    className="w-full bg-surface-container-high border-none rounded-lg px-4 py-3 pr-12 text-sm font-mono tracking-widest"
                    type="password"
                    defaultValue="sk-••••••••••••••••••••••••••••••••"
                    readOnly
                  />
                  <button className="absolute right-3 top-1/2 -translate-y-1/2 text-on-surface-variant hover:text-primary transition-colors">
                    <span className="material-symbols-outlined text-sm">
                      visibility
                    </span>
                  </button>
                </div>
                <p className="mt-3 text-[11px] text-on-surface-variant/70 italic">
                  Used for GPT-4o semantic video analysis and viral clip
                  scoring.
                </p>
              </div>

              {/* Anthropic */}
              <div className="p-6 bg-surface-container-lowest rounded-xl border border-outline/10">
                <div className="flex justify-between items-center mb-4">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded bg-[#f24e1e] flex items-center justify-center">
                      <span className="material-symbols-outlined text-white text-lg">
                        psychology
                      </span>
                    </div>
                    <span className="font-semibold text-sm">
                      Anthropic API Key
                    </span>
                  </div>
                  <span className="px-3 py-1 bg-surface-variant text-on-surface-variant text-[10px] font-bold rounded-full uppercase tracking-tighter">
                    Not Connected
                  </span>
                </div>
                <div className="relative">
                  <input
                    className="w-full bg-surface-container-high border-none rounded-lg px-4 py-3 pr-12 text-sm font-mono tracking-widest placeholder:text-outline"
                    type="text"
                    placeholder="Enter Claude-3 API Key..."
                  />
                  <button className="absolute right-3 top-1/2 -translate-y-1/2 text-primary hover:scale-105 transition-all font-bold text-xs">
                    CONNECT
                  </button>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Sidebar Controls */}
        <aside className="col-span-12 lg:col-span-4 space-y-8">
          {/* Subscription Card */}
          <div className="bg-primary/10 p-8 rounded-xl border border-primary/20 relative overflow-hidden group">
            <div className="absolute -right-4 -top-4 w-24 h-24 bg-primary/20 rounded-full blur-2xl group-hover:scale-150 transition-transform" />
            <div className="flex justify-between items-start mb-6">
              <h3 className="font-headline text-lg">Subscription</h3>
              <span className="bg-primary text-on-primary px-3 py-1 rounded-full text-[10px] font-bold uppercase tracking-widest">
                Pro
              </span>
            </div>
            <div className="space-y-4 mb-8">
              <div className="flex justify-between items-end">
                <p className="text-on-surface-variant text-sm">
                  Credit Balance
                </p>
                <p className="text-3xl font-headline font-bold text-primary">
                  12,450
                </p>
              </div>
              <div className="w-full bg-surface-container-high h-2 rounded-full overflow-hidden">
                <div className="h-full bg-primary w-[75%] rounded-full shadow-[0_0_10px_rgba(208,188,255,0.4)]" />
              </div>
              <p className="text-[10px] text-on-surface-variant/60 uppercase tracking-widest">
                Next reset: Nov 12, 2024
              </p>
            </div>
            <button className="w-full bg-on-surface text-surface py-3 rounded-xl font-bold hover:bg-white transition-colors text-sm flex items-center justify-center gap-2">
              <span className="material-symbols-outlined text-sm">
                keyboard_double_arrow_up
              </span>
              Upgrade Plan
            </button>
          </div>

          {/* General Settings Card */}
          <div className="bg-surface-container-low p-8 rounded-xl">
            <h3 className="font-headline text-lg mb-8">Preferences</h3>
            <div className="space-y-8">
              {/* Theme Toggle */}
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-surface-container-high flex items-center justify-center">
                    <span className="material-symbols-outlined text-primary text-xl">
                      dark_mode
                    </span>
                  </div>
                  <div>
                    <p className="text-sm font-semibold">Obsidian Theme</p>
                    <p className="text-[11px] text-on-surface-variant">
                      Default dark interface
                    </p>
                  </div>
                </div>
                <button className="w-12 h-6 bg-primary rounded-full relative transition-all">
                  <div className="absolute right-1 top-1 w-4 h-4 bg-on-primary rounded-full" />
                </button>
              </div>

              {/* Notifications */}
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-surface-container-high flex items-center justify-center">
                    <span className="material-symbols-outlined text-on-surface-variant text-xl">
                      notifications_active
                    </span>
                  </div>
                  <div>
                    <p className="text-sm font-semibold">Export Alerts</p>
                    <p className="text-[11px] text-on-surface-variant">
                      Browser notifications
                    </p>
                  </div>
                </div>
                <button className="w-12 h-6 bg-surface-container-high rounded-full relative transition-all">
                  <div className="absolute left-1 top-1 w-4 h-4 bg-outline rounded-full" />
                </button>
              </div>

              {/* Language */}
              <div className="space-y-4 pt-4 border-t border-outline/10">
                <div className="flex items-center gap-3 mb-2">
                  <span className="material-symbols-outlined text-on-surface-variant text-lg">
                    language
                  </span>
                  <span className="text-xs font-label uppercase tracking-widest text-on-surface-variant">
                    Global Language
                  </span>
                </div>
                <select className="w-full bg-surface-container-high border-none rounded-lg px-4 py-3 text-sm focus:ring-1 ring-primary/40 appearance-none">
                  <option>English (United States)</option>
                  <option>Japanese (Tokyo)</option>
                  <option>German (Berlin)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Danger Zone */}
          <div className="p-8 rounded-xl border border-secondary/10 bg-secondary/5 hover:bg-secondary/10 transition-colors cursor-pointer group">
            <div className="flex items-center gap-4 mb-3">
              <span className="material-symbols-outlined text-secondary group-hover:animate-pulse">
                warning
              </span>
              <h3 className="font-headline text-lg text-secondary">Advanced</h3>
            </div>
            <p className="text-xs text-on-surface-variant leading-relaxed">
              Reset all project data, clear AI cache, or permanently delete
              account across all regions.
            </p>
          </div>
        </aside>
      </div>

      <footer className="mt-20 pt-8 border-t border-outline/10 flex flex-col md:flex-row justify-between items-center gap-4 pb-12">
        <div className="flex items-center gap-6 text-[10px] font-label uppercase tracking-[0.2em] text-on-surface-variant/40">
          <a className="hover:text-primary transition-colors" href="#">
            Privacy Policy
          </a>
          <a className="hover:text-primary transition-colors" href="#">
            Terms of Service
          </a>
          <a className="hover:text-primary transition-colors" href="#">
            API Status
          </a>
        </div>
        <p className="text-[10px] font-label uppercase tracking-[0.2em] text-on-surface-variant/40">
          © 2024 Kinetic Technologies Inc.
        </p>
      </footer>
    </>
  );
}

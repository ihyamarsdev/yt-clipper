"use client";

import Link from "next/link";

export default function VideosPage() {
  return (
    <>
      {/* Hero Header Section */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 mb-10">
        <div>
          <h2 className="font-headline text-5xl font-bold tracking-tight mb-2">
            Video Management
          </h2>
          <p className="text-on-surface-variant max-w-lg">
            Manage your digital library, track AI processing status, and export
            viral clips effortlessly.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button className="bg-surface-container-high px-5 py-3 rounded-xl flex items-center gap-2 hover:bg-surface-container-highest transition-all group">
            <span className="material-symbols-outlined text-outline group-hover:text-primary">
              filter_list
            </span>
            <span className="text-sm font-medium">Filters</span>
          </button>
          <button className="bg-primary text-on-primary px-6 py-3 rounded-xl flex items-center gap-2 font-bold hover:shadow-[0_0_15px_rgba(208,188,255,0.4)] transition-all">
            <span className="material-symbols-outlined text-lg">
              upload_file
            </span>
            <span>Upload Video</span>
          </button>
        </div>
      </div>

      {/* Dashboard Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-1 mb-10">
        <div className="bg-surface-container-low p-6 first:rounded-l-xl last:rounded-r-xl border-r border-outline/5">
          <p className="text-label text-[0.6875rem] uppercase tracking-widest text-outline mb-1">
            Total Projects
          </p>
          <p className="font-headline text-3xl font-bold">128</p>
        </div>
        <div className="bg-surface-container-low p-6 border-r border-outline/5">
          <p className="text-label text-[0.6875rem] uppercase tracking-widest text-outline mb-1">
            Processing
          </p>
          <div className="flex items-center gap-2">
            <p className="font-headline text-3xl font-bold">12</p>
            <span className="w-2 h-2 rounded-full bg-tertiary animate-pulse" />
          </div>
        </div>
        <div className="bg-surface-container-low p-6 border-r border-outline/5">
          <p className="text-label text-[0.6875rem] uppercase tracking-widest text-outline mb-1">
            Total Clips
          </p>
          <p className="font-headline text-3xl font-bold">1,402</p>
        </div>
        <div className="bg-surface-container-low p-6 last:rounded-r-xl">
          <p className="text-label text-[0.6875rem] uppercase tracking-widest text-outline mb-1">
            Viral Reach
          </p>
          <p className="font-headline text-3xl font-bold text-secondary">
            8.2M
          </p>
        </div>
      </div>

      {/* Project List Section */}
      <div className="space-y-4 mb-10">
        <div className="flex items-center justify-between px-4">
          <h3 className="font-headline text-xl font-bold">Recent Projects</h3>
          <div className="flex items-center gap-4">
            <span className="text-xs text-outline font-medium">
              Sort by:{" "}
              <button className="text-on-surface hover:text-primary underline decoration-primary/30 underline-offset-4">
                Recent
              </button>
            </span>
          </div>
        </div>

        {/* Table */}
        <div className="bg-surface-container-low rounded-xl overflow-hidden shadow-xl">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-surface-container/50">
                <th className="px-6 py-4 font-headline text-[0.6875rem] uppercase tracking-widest text-outline">
                  Video Preview
                </th>
                <th className="px-6 py-4 font-headline text-[0.6875rem] uppercase tracking-widest text-outline">
                  Project Name
                </th>
                <th className="px-6 py-4 font-headline text-[0.6875rem] uppercase tracking-widest text-outline">
                  Duration
                </th>
                <th className="px-6 py-4 font-headline text-[0.6875rem] uppercase tracking-widest text-outline">
                  AI Clips
                </th>
                <th className="px-6 py-4 font-headline text-[0.6875rem] uppercase tracking-widest text-outline">
                  Status
                </th>
                <th className="px-6 py-4 font-headline text-[0.6875rem] uppercase tracking-widest text-outline text-right">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-outline/10">
              {/* Row 1: Completed */}
              <tr className="group hover:bg-surface-container-high/50 transition-colors">
                <td className="px-6 py-4">
                  <Link
                    href="/videos/1"
                    className="relative w-32 h-18 rounded-lg overflow-hidden border border-outline/20 block hover:scale-105 transition-transform"
                  >
                    <div className="w-full h-full bg-gradient-to-br from-primary/20 to-secondary/20" />
                    <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                      <span className="material-symbols-outlined text-white text-2xl">
                        play_circle
                      </span>
                    </div>
                  </Link>
                </td>
                <td className="px-6 py-4">
                  <p className="font-bold text-on-surface">
                    Modern Architecture Trends 2024
                  </p>
                  <p className="text-xs text-outline mt-1">
                    Uploaded 2 hours ago
                  </p>
                </td>
                <td className="px-6 py-4 font-mono text-sm">24:12</td>
                <td className="px-6 py-4">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-bold">12</span>
                    <span className="text-[0.6rem] px-1.5 py-0.5 bg-primary/10 text-primary rounded font-bold uppercase">
                      Viral
                    </span>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-primary-container/20 text-primary-fixed-dim rounded-full text-xs font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-primary" />
                    Completed
                  </div>
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <Link
                      href="/videos/1"
                      className="p-2 hover:bg-primary/10 hover:text-primary rounded-lg transition-colors"
                      title="View Clips"
                    >
                      <span className="material-symbols-outlined text-lg">
                        visibility
                      </span>
                    </Link>
                    <button
                      className="p-2 hover:bg-primary/10 hover:text-primary rounded-lg transition-colors"
                      title="Edit"
                    >
                      <span className="material-symbols-outlined text-lg">
                        edit
                      </span>
                    </button>
                    <button
                      className="p-2 hover:bg-error-container/20 hover:text-error rounded-lg transition-colors"
                      title="Delete"
                    >
                      <span className="material-symbols-outlined text-lg">
                        delete
                      </span>
                    </button>
                  </div>
                </td>
              </tr>

              {/* Row 2: Processing */}
              <tr className="group hover:bg-surface-container-high/50 transition-colors">
                <td className="px-6 py-4">
                  <div className="relative w-32 h-18 rounded-lg overflow-hidden border border-outline/20 grayscale opacity-50">
                    <div className="w-full h-full bg-surface-container-high" />
                    <div className="absolute inset-0 flex items-center justify-center">
                      <span className="material-symbols-outlined text-tertiary animate-spin text-2xl">
                        sync
                      </span>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <p className="font-bold text-on-surface">
                    The AI Revolution: Part 2
                  </p>
                  <p className="text-xs text-outline mt-1">
                    Uploaded 45 mins ago
                  </p>
                </td>
                <td className="px-6 py-4 font-mono text-sm">45:00</td>
                <td className="px-6 py-4">
                  <span className="text-sm italic text-outline">
                    Analyzing...
                  </span>
                </td>
                <td className="px-6 py-4">
                  <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-tertiary-container/20 text-tertiary rounded-full text-xs font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-tertiary animate-pulse" />
                    Processing
                  </div>
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <button className="p-2 opacity-30 cursor-not-allowed">
                      <span className="material-symbols-outlined text-lg">
                        visibility
                      </span>
                    </button>
                    <button className="p-2 hover:bg-primary/10 hover:text-primary rounded-lg transition-colors">
                      <span className="material-symbols-outlined text-lg">
                        edit
                      </span>
                    </button>
                    <button className="p-2 hover:bg-error-container/20 hover:text-error rounded-lg transition-colors">
                      <span className="material-symbols-outlined text-lg">
                        delete
                      </span>
                    </button>
                  </div>
                </td>
              </tr>

              {/* Row 3: Completed */}
              <tr className="group hover:bg-surface-container-high/50 transition-colors">
                <td className="px-6 py-4">
                  <Link
                    href="/videos/3"
                    className="relative w-32 h-18 rounded-lg overflow-hidden border border-outline/20 block hover:scale-105 transition-transform"
                  >
                    <div className="w-full h-full bg-gradient-to-br from-secondary/20 to-tertiary/20" />
                    <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                      <span className="material-symbols-outlined text-white text-2xl">
                        play_circle
                      </span>
                    </div>
                  </Link>
                </td>
                <td className="px-6 py-4">
                  <p className="font-bold text-on-surface">
                    Mechanical Keyboards 101
                  </p>
                  <p className="text-xs text-outline mt-1">
                    Uploaded Yesterday
                  </p>
                </td>
                <td className="px-6 py-4 font-mono text-sm">12:35</td>
                <td className="px-6 py-4">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-bold">8</span>
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-primary-container/20 text-primary-fixed-dim rounded-full text-xs font-bold">
                    <span className="w-1.5 h-1.5 rounded-full bg-primary" />
                    Completed
                  </div>
                </td>
                <td className="px-6 py-4 text-right">
                  <div className="flex items-center justify-end gap-2">
                    <Link
                      href="/videos/3"
                      className="p-2 hover:bg-primary/10 hover:text-primary rounded-lg transition-colors"
                    >
                      <span className="material-symbols-outlined text-lg">
                        visibility
                      </span>
                    </Link>
                    <button className="p-2 hover:bg-primary/10 hover:text-primary rounded-lg transition-colors">
                      <span className="material-symbols-outlined text-lg">
                        edit
                      </span>
                    </button>
                    <button className="p-2 hover:bg-error-container/20 hover:text-error rounded-lg transition-colors">
                      <span className="material-symbols-outlined text-lg">
                        delete
                      </span>
                    </button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* Pagination */}
      <div className="flex items-center justify-between px-2 py-4">
        <p className="text-xs text-outline">
          Showing <span className="text-on-surface font-bold">1-10</span> of{" "}
          <span className="text-on-surface font-bold">128</span> videos
        </p>
        <div className="flex items-center gap-1">
          <button className="p-2 rounded-lg hover:bg-surface-container-high text-outline hover:text-on-surface transition-colors">
            <span className="material-symbols-outlined">chevron_left</span>
          </button>
          <button className="px-4 py-2 rounded-lg bg-primary text-on-primary text-xs font-bold">
            1
          </button>
          <button className="px-4 py-2 rounded-lg hover:bg-surface-container-high text-xs font-bold text-outline hover:text-on-surface transition-colors">
            2
          </button>
          <button className="px-4 py-2 rounded-lg hover:bg-surface-container-high text-xs font-bold text-outline hover:text-on-surface transition-colors">
            3
          </button>
          <span className="px-2 text-outline">...</span>
          <button className="px-4 py-2 rounded-lg hover:bg-surface-container-high text-xs font-bold text-outline hover:text-on-surface transition-colors">
            13
          </button>
          <button className="p-2 rounded-lg hover:bg-surface-container-high text-outline hover:text-on-surface transition-colors">
            <span className="material-symbols-outlined">chevron_right</span>
          </button>
        </div>
      </div>

      {/* CTA Area */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-10">
        <div className="md:col-span-2 relative h-48 rounded-xl overflow-hidden group">
          <div className="absolute inset-0 bg-gradient-to-r from-primary/20 to-transparent z-10" />
          <div className="absolute inset-0 bg-gradient-to-br from-surface-container-low to-surface-container-high" />
          <div className="relative z-20 p-8 h-full flex flex-col justify-center">
            <h4 className="font-headline text-2xl font-bold mb-2">
              Automate Your Workflow
            </h4>
            <p className="text-on-surface-variant max-w-sm text-sm">
              Connect your YouTube or Twitch account to automatically pull your
              latest streams for clipping.
            </p>
            <button className="mt-4 w-fit bg-on-surface text-surface px-6 py-2 rounded-xl text-sm font-bold hover:bg-primary hover:text-on-primary transition-all">
              Link Channels
            </button>
          </div>
        </div>
        <div className="bg-surface-container-low p-8 rounded-xl flex flex-col justify-center border border-outline/10">
          <div className="w-12 h-12 rounded-full bg-secondary-fixed-dim/10 text-secondary mb-4 flex items-center justify-center">
            <span
              className="material-symbols-outlined"
              style={{fontVariationSettings: "'FILL' 1"}}
            >
              stars
            </span>
          </div>
          <h4 className="font-headline text-xl font-bold mb-2">
            Viral Insights
          </h4>
          <p className="text-on-surface-variant text-sm mb-4">
            Our AI detected that gaming content with face-cams performs 40%
            better this week.
          </p>
          <a
            className="text-primary text-xs font-bold uppercase tracking-widest hover:underline decoration-2"
            href="#"
          >
            Read Report →
          </a>
        </div>
      </div>
    </>
  );
}

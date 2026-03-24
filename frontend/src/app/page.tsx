import Link from "next/link";

export default function HomePage() {
  return (
    <main className="page-shell page-shell-top landing-page">
      <div className="bg-mesh" />
      <div className="landing-shell">
        <section className="surface-panel hero-panel landing-hero-panel">
          <div className="landing-hero-grid">
            <div className="hero-content landing-hero-copy">
              <div className="hero-copy">
                <p className="eyebrow font-display">Professional Clipping Platform</p>
                <h1 className="hero-title font-display">
                  Intelligent Video Summarization & Clipping.
                </h1>
                <p className="hero-description">
                  Streamline your content workflow. Instantly generate precise video segments manually, or deploy our AI analysis engine to auto-detect and export the highest-value highlights.
                </p>
              </div>

              <div className="action-row landing-actions">
                <Link href="/generate" className="action-primary">
                  Start Processing
                </Link>
                <Link href="/clips" className="action-secondary">
                  View Exports
                </Link>
              </div>
            </div>

            <div className="landing-aside-grid">
              <div className="feature-mini">
                <div className="feature-icon" aria-hidden="true">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{color: "var(--accent-primary)"}}><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>
                </div>
                <div>
                  <p className="feature-title">AI Content Analysis</p>
                  <p className="feature-text">Automated highlight detection using advanced transcript parsing.</p>
                </div>
              </div>
              <div className="feature-mini">
                <div className="feature-icon" aria-hidden="true">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{color: "var(--accent-primary)"}}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>
                </div>
                <div>
                  <p className="feature-title">Asset Caching</p>
                  <p className="feature-text">High-performance local caching for recurring video sources.</p>
                </div>
              </div>
              <div className="feature-mini">
                <div className="feature-icon" aria-hidden="true">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{color: "var(--accent-primary)"}}><path d="M5 22h14M5 2h14M12 15v-6"/></svg>
                </div>
                <div>
                  <p className="feature-title">Precision Controls</p>
                  <p className="feature-text">Millisecond-accurate timestamp selection for exact cuts.</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="surface-panel landing-section-panel landing-control-panel">
          <h2 className="manager-title font-display">System Modules</h2>
          <div className="landing-route-grid">
            <Link href="/generate" className="landing-route-card">
              <p className="metric-label">Engine</p>
              <h3 className="video-card-title">Clip Generator</h3>
              <p className="metric-text">
                Initialize new clipping jobs with AI assistance or manual targeting.
              </p>
            </Link>

            <Link href="/clips" className="landing-route-card">
              <p className="metric-label">Exports</p>
              <h3 className="video-card-title">Job History</h3>
              <p className="metric-text">
                Monitor active tasks and access finalized video exports.
              </p>
            </Link>

            <Link href="/manager" className="landing-route-card">
              <p className="metric-label">Storage</p>
              <h3 className="video-card-title">Source Cache</h3>
              <p className="metric-text">
                Manage internal storage and cached video assets for optimization.
              </p>
            </Link>
          </div>
        </section>
      </div>
    </main>
  );
}

import Link from "next/link";

import { AutoClipAnalyzer } from "../../components/AutoClipAnalyzer";

export default function GeneratePage() {
  return (
    <main className="page-shell page-shell-top">
      <div className="bg-mesh" />
      <div className="page-grid page-grid-generator">
        <section className="surface-panel hero-panel generator-overview-panel">
          <div className="hero-content">
            <div className="hero-copy generator-copy">
              <p className="eyebrow font-display">Clip Generation Engine</p>
              <h1 className="hero-title font-display">Automated Video Analysis & Extraction</h1>
              <p className="hero-description">
                Input a source URL or select a cached asset to initialize the AI analysis pipeline. Define your extraction parameters and monitor the generation of high-value segments in real-time.
              </p>
            </div>

            <div className="action-row generator-actions">
              <Link href="/" className="action-secondary">
                Back to landing
              </Link>
              <Link href="/clips" className="action-secondary">
                View clip history
              </Link>
            </div>

            <div className="metric-grid">
              <article className="metric-card">
                <p className="metric-label">Source</p>
                <p className="metric-title">URL or cached source</p>
                <p className="metric-text">
                  Swap between direct YouTube input and reusable cached videos without leaving the page.
                </p>
              </article>

              <article className="metric-card">
                <p className="metric-label">Creation</p>
                <p className="metric-title">Multi-clip generation</p>
                <p className="metric-text">
                  Ask for several highlights, then let the app spin each recommendation into its own clip job.
                </p>
              </article>

              <article className="metric-card">
                <p className="metric-label">Status</p>
                <p className="metric-title">Per-clip visibility</p>
                <p className="metric-text">
                  Watch each result advance from analysis to download and move into the clips page when you need history.
                </p>
              </article>
            </div>
          </div>
        </section>

        <section className="surface-panel form-panel generator-form-panel">
          <AutoClipAnalyzer />
        </section>
      </div>
    </main>
  );
}

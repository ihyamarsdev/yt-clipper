import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="footer-container">
        <div className="footer-brand">
          <p className="footer-logo font-display">YT Clipper</p>
          <p className="footer-text">Professional Video Extraction Engine</p>
        </div>
        <div className="footer-links">
          <Link href="/generate" className="footer-link">Generate</Link>
          <Link href="/clips" className="footer-link">Exports</Link>
          <Link href="/manager" className="footer-link">Cache</Link>
        </div>
      </div>
      <div className="footer-bottom">
        <p>&copy; {new Date().getFullYear()} YT Clipper. All rights reserved.</p>
      </div>
    </footer>
  );
}

"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/generate", label: "Create" },
  { href: "/clips", label: "My Clips" },
  { href: "/manager", label: "Cache" },
];

function isActiveRoute(pathname: string, href: string): boolean {
  if (href === "/") {
    return pathname === href;
  }

  return pathname === href || pathname.startsWith(`${href}/`);
}

export function SiteHeader() {
  const pathname = usePathname();

  return (
    <nav className="navbar">
      <div className="nav-container">
        <div className="nav-brand-group">
          <div className="nav-logo font-display">
            <Link href="/">YT Clipper</Link>
          </div>
          <p className="nav-kicker">Professional Clip Generator</p>
        </div>

        <div className="nav-links">
          {navItems.map((item) => {
            const isActive = isActiveRoute(pathname, item.href);

            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={isActive ? "page" : undefined}
                className={`nav-link ${isActive ? "nav-link-active" : ""}`}
              >
                {item.label}
              </Link>
            );
          })}
        </div>

        <div className="nav-actions">
          <Link href="/generate" className="nav-cta">
            New Clip
          </Link>
        </div>
      </div>
    </nav>
  );
}

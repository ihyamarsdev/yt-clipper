"use client";

import Link from "next/link";
import {usePathname} from "next/navigation";
import {useRouter} from "next/navigation";
import {authService, User} from "../services/auth";
import {useEffect, useState} from "react";

interface SidebarProps {
  user?: User | null;
}

const navItems = [
  {href: "/", icon: "home", label: "Home"},
  {href: "/videos", icon: "movie_filter", label: "Video Management"},
  {href: "/queue", icon: "hourglass_empty", label: "Queue"},
  {href: "/credits", icon: "payments", label: "Credits"},
  {href: "/settings", icon: "settings", label: "Settings"},
];

export function Sidebar({user}: SidebarProps) {
  const pathname = usePathname();
  const router = useRouter();

  const handleLogout = async () => {
    await authService.logout();
    router.push("/login");
  };

  return (
    <aside className="fixed left-0 top-0 h-full flex flex-col w-64 border-r border-primary/15 bg-surface shadow-2xl z-50">
      <div className="p-8">
        <h1 className="text-xl font-bold text-primary tracking-tighter font-headline">
          Kinetic Editor
        </h1>
        <p className="font-headline tracking-wide uppercase text-[0.6875rem] text-on-surface-variant mt-1">
          The Digital Curator
        </p>
      </div>

      <nav className="flex-1 px-4 space-y-2 mt-4">
        {navItems.map((item) => {
          const isActive =
            pathname === item.href ||
            (item.href !== "/" && pathname.startsWith(item.href));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-colors font-headline tracking-wide uppercase text-[0.6875rem] ${
                isActive
                  ? "text-primary bg-primary/10 font-bold"
                  : "text-on-surface/60 hover:text-on-surface hover:bg-primary/5"
              }`}
            >
              <span className="material-symbols-outlined">{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="p-6 mt-auto">
        <button className="w-full bg-primary text-on-primary font-headline font-bold py-4 rounded-xl shadow-lg hover:shadow-primary/20 transition-all flex items-center justify-center gap-2">
          <span className="material-symbols-outlined">add</span>
          New Project
        </button>
      </div>

      {user && (
        <div className="p-6 flex items-center gap-3 border-t border-outline/15">
          <div className="h-10 w-10 rounded-full bg-primary-container flex items-center justify-center overflow-hidden">
            {user.name ? (
              <span className="text-on-primary-container font-bold">
                {user.name.charAt(0).toUpperCase()}
              </span>
            ) : (
              <span className="material-symbols-outlined text-on-primary-container">
                person
              </span>
            )}
          </div>
          <div className="flex flex-col flex-1 min-w-0">
            <span className="text-sm font-bold text-on-surface truncate">
              {user.name || user.email}
            </span>
            <span className="text-[0.6875rem] text-on-surface-variant">
              {user.is_superuser ? "Admin" : "Pro Member"}
            </span>
          </div>
          <button
            onClick={handleLogout}
            className="p-2 text-on-surface-variant hover:text-error transition-colors"
            title="Logout"
          >
            <span className="material-symbols-outlined">logout</span>
          </button>
        </div>
      )}
    </aside>
  );
}

export function TopNavBar() {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    if (authService.isAuthenticated()) {
      authService
        .getCurrentUser()
        .then(setUser)
        .catch(() => {
          authService.logout();
        });
    }
  }, []);

  return (
    <header className="sticky top-0 z-40 flex items-center justify-between px-8 w-full ml-64 h-16 bg-surface/60 backdrop-blur-xl border-b border-outline/10">
      <div className="flex items-center flex-1 max-w-xl">
        <div className="relative w-full group">
          <span className="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-on-surface-variant">
            search
          </span>
          <input
            className="w-full bg-surface-container-low border-none rounded-xl py-2 pl-10 pr-4 focus:ring-1 focus:ring-primary text-sm transition-all placeholder:text-outline"
            placeholder="Search projects or clips..."
            type="text"
          />
        </div>
      </div>

      <div className="flex items-center gap-6">
        <div className="flex items-center gap-4">
          <button className="p-2 text-on-surface-variant hover:text-primary transition-all">
            <span className="material-symbols-outlined">notifications</span>
          </button>
          <button className="p-2 text-on-surface-variant hover:text-secondary transition-all">
            <span className="material-symbols-outlined">bolt</span>
          </button>
        </div>
        <div className="h-8 w-[1px] bg-outline/20 mx-2" />
        <div className="flex items-center gap-3">
          <div className="text-right">
            <p className="text-xs font-bold">{user?.name || "User"}</p>
            <p className="text-[10px] text-on-surface-variant uppercase tracking-widest">
              {user?.is_superuser ? "Admin" : "Pro Member"}
            </p>
          </div>
          <div className="h-10 w-10 rounded-full bg-primary-container flex items-center justify-center overflow-hidden">
            {user?.name ? (
              <span className="text-on-primary-container font-bold">
                {user.name.charAt(0).toUpperCase()}
              </span>
            ) : (
              <span className="material-symbols-outlined text-on-primary-container text-sm">
                person
              </span>
            )}
          </div>
        </div>
      </div>
    </header>
  );
}

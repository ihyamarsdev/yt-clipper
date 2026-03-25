"use client";

import {useState} from "react";
import Link from "next/link";
import {useRouter} from "next/navigation";
import {authService} from "../services/auth";

export default function RegisterPage() {
  const router = useRouter();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setIsLoading(true);

    try {
      await authService.register({email, password, name: name || undefined});
      // Auto-login after registration
      await authService.login({email, password});
      router.push("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <main className="flex min-h-screen">
      {/* Left Side: Visual Narrative */}
      <section className="hidden lg:flex lg:w-1/2 relative overflow-hidden bg-surface-container-lowest items-center justify-center p-20">
        {/* Background Radial Gradient */}
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_50%,rgba(208,188,255,0.08),transparent_70%)]" />
        <div className="relative z-10 max-w-xl">
          {/* Brand */}
          <div className="mb-12">
            <span className="text-3xl font-headline font-bold text-primary tracking-tighter">
              Kinetic Editor
            </span>
          </div>
          <h1 className="font-headline text-5xl font-bold text-on-surface leading-tight tracking-tight mb-8">
            Start creating{" "}
            <span className="text-primary italic">viral clips</span> in minutes.
          </h1>
          {/* Product Preview Card */}
          <div className="relative group">
            {/* Ghost Border */}
            <div className="absolute -inset-1 bg-gradient-to-r from-primary/20 to-secondary/20 rounded-xl blur opacity-75 group-hover:opacity-100 transition duration-1000 group-hover:duration-200" />
            <div className="relative bg-surface-container-low rounded-xl overflow-hidden shadow-2xl">
              <div className="bg-gradient-to-br from-surface-container to-surface-container-high aspect-video flex items-center justify-center">
                <span className="material-symbols-outlined text-6xl text-primary/50">
                  movie_filter
                </span>
              </div>
              {/* AI Overlay Chips */}
              <div className="absolute top-4 right-4 flex gap-2">
                <span className="bg-primary-container text-on-primary-container text-[0.6875rem] font-label font-bold uppercase tracking-wider px-3 py-1 rounded-full">
                  AI Powered
                </span>
              </div>
              <div className="absolute bottom-0 inset-x-0 h-24 bg-gradient-to-t from-surface-container-lowest to-transparent flex items-end p-6">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-secondary-container flex items-center justify-center">
                    <span className="material-symbols-outlined text-on-secondary-container">
                      auto_awesome
                    </span>
                  </div>
                  <div>
                    <p className="text-xs font-label uppercase tracking-widest text-on-surface-variant">
                      Smart Clipping
                    </p>
                    <p className="text-sm font-semibold">
                      15 viral clips from 1 video...
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Right Side: Register Form */}
      <section className="w-full lg:w-1/2 flex flex-col justify-center items-center p-8 sm:p-12 lg:p-24 bg-surface">
        <div className="w-full max-w-md space-y-10">
          {/* Mobile Logo */}
          <div className="lg:hidden mb-12 flex justify-center">
            <span className="text-2xl font-headline font-bold text-primary tracking-tighter">
              Kinetic Editor
            </span>
          </div>

          <div className="space-y-3">
            <h2 className="font-headline text-3xl font-bold tracking-tight">
              Create Account
            </h2>
            <p className="text-on-surface-variant">
              Start your viral content journey today.
            </p>
          </div>

          {/* Google OAuth */}
          <button className="w-full flex items-center justify-center gap-3 bg-surface-container-low hover:bg-surface-container-high text-on-surface font-medium py-3.5 px-6 rounded-xl border border-outline/15 transition-all duration-300 group">
            <svg
              className="w-5 h-5 group-hover:scale-110 transition-transform"
              viewBox="0 0 24 24"
            >
              <path
                d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                fill="#4285F4"
              />
              <path
                d="M12 23c2.97 0 5.46-.98 7.28-2.65l-3.57-2.77c-1.01.68-2.33 1.09-3.71 1.09-2.85 0-5.27-1.92-6.13-4.51H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                fill="#34A853"
              />
              <path
                d="M5.87 14.16c-.22-.66-.35-1.36-.35-2.08s.13-1.42.35-2.08V7.16H2.18C1.43 8.62 1 10.26 1 12s.43 3.38 1.18 4.84l3.69-2.84z"
                fill="#FBBC05"
              />
              <path
                d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.16l3.69 2.84c.86-2.59 3.28-4.51 6.13-4.51z"
                fill="#EA4335"
              />
            </svg>
            <span>Continue with Google</span>
          </button>

          <div className="relative flex items-center py-2">
            <div className="flex-grow border-t border-outline/15" />
            <span className="flex-shrink mx-4 text-xs font-label uppercase tracking-widest text-outline">
              or email
            </span>
            <div className="flex-grow border-t border-outline/15" />
          </div>

          {/* Error Message */}
          {error && (
            <div className="bg-error-container text-on-error-container px-4 py-3 rounded-lg text-sm">
              {error}
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="space-y-2">
              <label
                className="block text-xs font-label uppercase tracking-widest text-on-surface-variant ml-1"
                htmlFor="name"
              >
                Full Name
              </label>
              <input
                className="w-full bg-surface-container-low border-none rounded-lg p-4 text-on-surface focus:ring-1 focus:ring-primary focus:bg-surface-container-high transition-all outline-none placeholder:text-outline/50"
                id="name"
                type="text"
                placeholder="John Doe"
                value={name}
                onChange={(e) => setName(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label
                className="block text-xs font-label uppercase tracking-widest text-on-surface-variant ml-1"
                htmlFor="email"
              >
                Email Address
              </label>
              <input
                className="w-full bg-surface-container-low border-none rounded-lg p-4 text-on-surface focus:ring-1 focus:ring-primary focus:bg-surface-container-high transition-all outline-none placeholder:text-outline/50"
                id="email"
                type="email"
                placeholder="curator@kinetic.ai"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <div className="space-y-2">
              <label
                className="block text-xs font-label uppercase tracking-widest text-on-surface-variant ml-1"
                htmlFor="password"
              >
                Password
              </label>
              <input
                className="w-full bg-surface-container-low border-none rounded-lg p-4 text-on-surface focus:ring-1 focus:ring-primary focus:bg-surface-container-high transition-all outline-none placeholder:text-outline/50"
                id="password"
                type="password"
                placeholder="Min. 8 characters"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                minLength={8}
              />
            </div>
            <button
              type="submit"
              disabled={isLoading}
              className="w-full bg-primary text-on-primary font-bold py-4 rounded-xl hover:scale-[1.02] active:scale-[0.98] transition-all duration-300 shadow-lg shadow-primary/20 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? "Creating account..." : "Create Account"}
            </button>
          </form>

          <p className="text-center text-sm text-on-surface-variant">
            Already have an account?{" "}
            <Link
              className="text-primary font-semibold hover:underline decoration-primary/30 underline-offset-4 ml-1"
              href="/login"
            >
              Sign In
            </Link>
          </p>

          {/* Footer Links */}
          <footer className="pt-12 flex justify-center gap-6">
            <a
              className="text-[0.6875rem] font-label uppercase tracking-widest text-outline hover:text-on-surface transition-colors"
              href="#"
            >
              Terms
            </a>
            <a
              className="text-[0.6875rem] font-label uppercase tracking-widest text-outline hover:text-on-surface transition-colors"
              href="#"
            >
              Privacy Policy
            </a>
          </footer>
        </div>
      </section>

      {/* Background Decoration */}
      <div className="fixed top-0 right-0 -z-10 w-64 h-64 bg-primary/5 rounded-full blur-3xl opacity-20" />
      <div className="fixed bottom-0 left-0 -z-10 w-96 h-96 bg-secondary/5 rounded-full blur-3xl opacity-10" />
    </main>
  );
}

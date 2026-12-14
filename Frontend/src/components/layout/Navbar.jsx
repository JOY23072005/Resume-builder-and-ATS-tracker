import { useEffect, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  BriefcaseBusiness,
  ChevronDown,
  LayoutDashboard,
  LogOut,
  Menu,
  Settings,
  User,
  X,
} from "lucide-react";

import BrandMark from "../ui/BrandMark";
import ThemeToggle from "../ThemeToggle";
import TopProgressBar from "../TopProgressBar";
import { useAuth } from "../../context/AuthContext";

const MARKETING_LINKS = [
  { label: "Features", href: "/#features" },
  { label: "ATS score", href: "/#ats" },
  { label: "Jobs", href: "/#jobs" },
  { label: "Templates", href: "/#templates" },
  { label: "FAQ", href: "/#faq" },
];

const APP_LINKS = [
  { label: "Dashboard", to: "/dashboard", icon: LayoutDashboard },
  { label: "Job matches", to: "/jobs", icon: BriefcaseBusiness },
  { label: "Profile", to: "/profile", icon: User },
  { label: "Settings", to: "/settings", icon: Settings },
];

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <>
      <nav
        className={`fixed inset-x-0 top-0 z-50 border-b backdrop-blur-xl transition-shadow duration-300 ${
          scrolled
            ? "border-border/80 bg-background/90 shadow-sm"
            : "border-transparent bg-background/70"
        }`}
      >
        <div className="container-page flex h-[72px] items-center justify-between gap-4">
          <div className="flex items-center gap-8">
            <BrandMark />
            <div className="hidden items-center gap-6 lg:flex">
              {MARKETING_LINKS.map((link) => (
                <a
                  key={link.label}
                  href={link.href}
                  className="text-[13px] font-semibold text-muted-foreground transition hover:text-foreground"
                >
                  {link.label}
                </a>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            <ThemeToggle />

            {user ? (
              <div className="relative hidden sm:block">
                <button
                  type="button"
                  onClick={() => setMenuOpen((open) => !open)}
                  className="flex items-center gap-2 rounded-full border border-border bg-card py-1.5 pl-1.5 pr-3 text-sm font-semibold transition hover:border-primary/40"
                  aria-expanded={menuOpen}
                >
                  {user.avatar_url ? (
                    <img
                      src={user.avatar_url}
                      alt=""
                      className="h-7 w-7 rounded-full object-cover"
                    />
                  ) : (
                    <span className="grid h-7 w-7 place-items-center rounded-full bg-primary/10 text-xs font-extrabold text-primary">
                      {(user.name || "R").charAt(0).toUpperCase()}
                    </span>
                  )}
                  <span className="hidden max-w-28 truncate md:block">
                    {user.name?.split(" ")[0]}
                  </span>
                  <ChevronDown
                    size={14}
                    className={`transition ${menuOpen ? "rotate-180" : ""}`}
                  />
                </button>

                {menuOpen && (
                  <>
                    <button
                      type="button"
                      aria-label="Close menu"
                      className="fixed inset-0 z-40 cursor-default"
                      onClick={() => setMenuOpen(false)}
                    />
                    <div className="absolute right-0 top-full z-50 mt-2 w-56 overflow-hidden rounded-2xl border border-border bg-card p-1.5 shadow-lift">
                      {APP_LINKS.map((item) => (
                        <NavLink
                          key={item.to}
                          to={item.to}
                          onClick={() => setMenuOpen(false)}
                          className={({ isActive }) =>
                            `flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-sm font-semibold transition ${
                              isActive
                                ? "bg-primary/10 text-primary"
                                : "hover:bg-surface"
                            }`
                          }
                        >
                          <item.icon size={15} />
                          {item.label}
                        </NavLink>
                      ))}
                      <div className="my-1 h-px bg-border" />
                      <button
                        type="button"
                        onClick={handleLogout}
                        className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-sm font-semibold text-muted-foreground transition hover:bg-surface hover:text-foreground"
                      >
                        <LogOut size={15} />
                        Log out
                      </button>
                    </div>
                  </>
                )}
              </div>
            ) : (
              <div className="hidden items-center gap-1 sm:flex">
                <Link
                  to="/login"
                  className="rounded-full px-4 py-2 text-sm font-semibold text-foreground transition hover:bg-muted"
                >
                  Log in
                </Link>
                <Link
                  to="/signup"
                  className="rounded-full bg-primary px-4 py-2.5 text-sm font-bold text-primary-foreground shadow-sm shadow-primary/20 transition hover:bg-primary/90"
                >
                  Start free
                </Link>
              </div>
            )}

            <button
              type="button"
              onClick={() => setMobileOpen((open) => !open)}
              className="grid h-10 w-10 place-items-center rounded-full border border-border bg-card sm:hidden"
              aria-label={mobileOpen ? "Close menu" : "Open menu"}
              aria-expanded={mobileOpen}
            >
              {mobileOpen ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>
        </div>

        <TopProgressBar />

        {mobileOpen && (
          <div className="border-t border-border bg-background sm:hidden">
            <div className="container-page space-y-1 py-4">
              {MARKETING_LINKS.map((link) => (
                <a
                  key={link.label}
                  href={link.href}
                  onClick={() => setMobileOpen(false)}
                  className="block rounded-xl px-3 py-2.5 text-sm font-semibold text-muted-foreground hover:bg-surface"
                >
                  {link.label}
                </a>
              ))}

              <div className="my-2 h-px bg-border" />

              {user ? (
                <>
                  {APP_LINKS.map((item) => (
                    <Link
                      key={item.to}
                      to={item.to}
                      onClick={() => setMobileOpen(false)}
                      className="flex items-center gap-2.5 rounded-xl px-3 py-2.5 text-sm font-semibold hover:bg-surface"
                    >
                      <item.icon size={16} />
                      {item.label}
                    </Link>
                  ))}
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2.5 text-sm font-semibold text-muted-foreground hover:bg-surface"
                  >
                    <LogOut size={16} />
                    Log out
                  </button>
                </>
              ) : (
                <div className="grid grid-cols-2 gap-2 pt-1">
                  <Link
                    to="/login"
                    className="rounded-full border border-border px-4 py-2.5 text-center text-sm font-semibold"
                  >
                    Log in
                  </Link>
                  <Link
                    to="/signup"
                    className="rounded-full bg-primary px-4 py-2.5 text-center text-sm font-bold text-primary-foreground"
                  >
                    Start free
                  </Link>
                </div>
              )}
            </div>
          </div>
        )}
      </nav>
    </>
  );
}

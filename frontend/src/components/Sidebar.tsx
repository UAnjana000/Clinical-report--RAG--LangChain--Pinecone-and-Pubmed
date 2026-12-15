import { NavLink } from "react-router-dom";

const links = [
  { to: "/home", label: "Home" },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/upload", label: "Upload Report" },
  { to: "/analysis", label: "Analysis" },
  { to: "/history", label: "History" },
  { to: "/settings", label: "Settings" },
];

export function Sidebar() {
  return (
    <aside className="glass neon-border shrink-0 p-3 md:w-64 md:p-4">
      <div className="mb-8 hidden text-xl font-bold text-[#00FFFF] md:block">DeepCare</div>
      <nav aria-label="Main navigation" className="flex flex-wrap gap-1 md:flex-col md:gap-2">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              `rounded-lg px-3 py-2 text-sm transition ${
                isActive
                  ? "bg-[#00FFFF]/10 text-[#00FFFF] neon-border"
                  : "text-[#9ec8d8] hover:bg-white/5 hover:text-[#00E5FF]"
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}

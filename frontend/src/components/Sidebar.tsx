import { NavLink } from "react-router-dom";

const links = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/upload", label: "Upload Report" },
  { to: "/analysis", label: "Analysis" },
  { to: "/history", label: "History" },
  { to: "/settings", label: "Settings" },
];

export function Sidebar() {
  return (
    <aside className="glass neon-border hidden min-h-screen w-64 flex-col p-4 md:flex">
      <div className="mb-8 text-xl font-bold text-[#00FFFF]">DeepCare</div>
      <nav className="flex flex-col gap-2">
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

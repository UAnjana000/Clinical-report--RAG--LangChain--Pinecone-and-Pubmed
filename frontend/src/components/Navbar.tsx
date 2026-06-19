import { useAuth } from "@/context/AuthContext";

interface NavbarProps {
  title: string;
}

export function Navbar({ title }: NavbarProps) {
  const { user, logout } = useAuth();
  return (
    <header className="glass neon-border mb-4 flex items-center justify-between rounded-xl px-4 py-3">
      <h1 className="page-title">{title}</h1>
      <div className="flex items-center gap-3 text-sm">
        <span className="muted hidden sm:inline">{user?.name}</span>
        <button type="button" className="btn-ghost" onClick={logout}>
          Logout
        </button>
      </div>
    </header>
  );
}

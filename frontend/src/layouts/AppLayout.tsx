import { Outlet, useLocation } from "react-router-dom";
import { Sidebar } from "@/components/Sidebar";
import { Navbar } from "@/components/Navbar";
import { Disclaimer } from "@/components/Disclaimer";

const titles: Record<string, string> = {
  "/home": "Home",
  "/dashboard": "Dashboard",
  "/upload": "Upload Report",
  "/analysis": "Analysis",
  "/history": "History",
  "/settings": "Settings",
};

export function AppLayout() {
  const { pathname } = useLocation();
  const title = titles[pathname] ?? "DeepCare";

  return (
    <div className="flex min-h-screen flex-col bg-black md:flex-row">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col p-4 md:p-6">
        <Navbar title={title} />
        <main className="flex-1">
          <Outlet />
        </main>
        <footer className="mt-6">
          <Disclaimer />
        </footer>
      </div>
    </div>
  );
}

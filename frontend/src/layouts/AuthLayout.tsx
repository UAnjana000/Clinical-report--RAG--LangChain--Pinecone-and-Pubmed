import { Navigate, Outlet } from "react-router-dom";
import { Disclaimer } from "@/components/Disclaimer";
import { useAuth } from "@/context/AuthContext";

export function AuthLayout() {
  const { isAuthenticated, isLoading } = useAuth();
  if (isLoading) return null;
  if (isAuthenticated) return <Navigate to="/home" replace />;

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-black p-4">
      <div className="mb-6 text-center">
        <h1 className="text-3xl font-bold text-[#00FFFF] neon-glow inline-block px-4">DeepCare</h1>
        <p className="mt-2 muted text-sm">Clinical decision support — not a diagnosis</p>
      </div>
      <div className="w-full max-w-md">
        <Outlet />
      </div>
      <footer className="mt-8 w-full max-w-2xl">
        <Disclaimer />
      </footer>
    </div>
  );
}

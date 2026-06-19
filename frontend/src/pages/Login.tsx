import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { useLogin } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import { pageVariants } from "@/lib/motion";

export function Login() {
  const navigate = useNavigate();
  const login = useLogin();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    try {
      await login.mutateAsync({ email, password });
      navigate("/dashboard");
    } catch {
      /* error shown below */
    }
  }

  return (
    <motion.form
      variants={pageVariants}
      initial="initial"
      animate="animate"
      onSubmit={handleSubmit}
      className="card space-y-4"
    >
      <h2 className="text-xl font-semibold text-[#00E5FF]">Sign in</h2>
      <input className="input" type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      <input className="input" type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      {login.isError ? <p className="text-sm text-[#ff6b6b]">{getErrorMessage(login.error)}</p> : null}
      <button type="submit" className="btn-primary w-full" disabled={login.isPending}>
        {login.isPending ? "Signing in..." : "Login"}
      </button>
      <p className="text-center text-sm muted">
        No account? <Link className="text-[#00FFFF]" to="/register">Register</Link>
      </p>
    </motion.form>
  );
}

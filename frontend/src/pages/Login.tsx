import { useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { useLogin } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import { pageVariants } from "@/lib/motion";

export function Login() {
  const login = useLogin();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const isSigningInAsGuest = login.isPending && login.variables === null;

  async function signIn(asGuest: boolean) {
    try {
      await login.mutateAsync(asGuest ? null : { email, password });
    } catch {
      /* error shown below */
    }
  }

  return (
    <motion.form
      variants={pageVariants}
      initial="initial"
      animate="animate"
      onSubmit={(event) => {
        event.preventDefault();
        if (!login.isPending) void signIn(false);
      }}
      className="card space-y-4"
    >
      <h2 className="text-xl font-semibold text-[#00E5FF]">Sign in</h2>
      <input className="input" type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      <input className="input" type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      {login.isError ? <p role="alert" className="text-sm text-[#ff6b6b]">{getErrorMessage(login.error)}</p> : null}
      <button type="submit" className="btn-primary w-full" disabled={login.isPending}>
        {login.isPending && !isSigningInAsGuest ? "Signing in..." : "Login"}
      </button>
      <button
        type="button"
        className="btn-ghost w-full"
        disabled={login.isPending}
        onClick={() => void signIn(true)}
      >
        {isSigningInAsGuest ? "Starting guest session..." : "Log in as guest"}
      </button>
      <p className="text-center text-sm muted">Try the sample lab report without creating an account.</p>
      <p className="text-center text-sm muted">
        No account? <Link className="text-[#00FFFF]" to="/register">Register</Link>
      </p>
    </motion.form>
  );
}

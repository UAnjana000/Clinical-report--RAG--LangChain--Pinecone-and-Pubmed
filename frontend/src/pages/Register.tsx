import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { useRegister, useLogin } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import { pageVariants } from "@/lib/motion";

export function Register() {
  const navigate = useNavigate();
  const register = useRegister();
  const login = useLogin();
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    gender: "",
    age: "",
  });

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    try {
      await register.mutateAsync({
        name: form.name,
        email: form.email,
        password: form.password,
        gender: form.gender || null,
        age: form.age ? Number(form.age) : null,
      });
      await login.mutateAsync({ email: form.email, password: form.password });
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
      className="card space-y-3"
    >
      <h2 className="text-xl font-semibold text-[#00E5FF]">Create account</h2>
      {(["name", "email", "password", "gender", "age"] as const).map((field) => (
        <input
          key={field}
          className="input"
          type={field === "password" ? "password" : field === "email" ? "email" : field === "age" ? "number" : "text"}
          placeholder={field.charAt(0).toUpperCase() + field.slice(1)}
          value={form[field]}
          onChange={(e) => setForm((f) => ({ ...f, [field]: e.target.value }))}
          required={field === "name" || field === "email" || field === "password"}
        />
      ))}
      {(register.isError || login.isError) ? (
        <p className="text-sm text-[#ff6b6b]">
          {getErrorMessage(register.error ?? login.error)}
        </p>
      ) : null}
      <button type="submit" className="btn-primary w-full" disabled={register.isPending || login.isPending}>
        {register.isPending ? "Creating..." : "Register"}
      </button>
      <p className="text-center text-sm muted">
        Have an account? <Link className="text-[#00FFFF]" to="/login">Login</Link>
      </p>
    </motion.form>
  );
}

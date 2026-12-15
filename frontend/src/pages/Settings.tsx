import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { Card } from "@/components/Card";
import { useProfile, useUpdateProfile } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import { pageVariants } from "@/lib/motion";

export function Settings() {
  const { data: profile } = useProfile();
  const update = useUpdateProfile();
  const [form, setForm] = useState({
    name: "",
    age: "",
    gender: "",
    height: "",
    weight: "",
    city: "",
    state: "",
  });

  useEffect(() => {
    if (profile) {
      setForm({
        name: profile.name ?? "",
        age: profile.age?.toString() ?? "",
        gender: profile.gender ?? "",
        height: profile.height?.toString() ?? "",
        weight: profile.weight?.toString() ?? "",
        city: profile.city ?? "",
        state: profile.state ?? "",
      });
    }
  }, [profile]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await update.mutateAsync({
      name: form.name,
      age: form.age ? Number(form.age) : null,
      gender: form.gender || null,
      height: form.height ? Number(form.height) : null,
      weight: form.weight ? Number(form.weight) : null,
      city: form.city || null,
      state: form.state || null,
    });
  }

  return (
    <motion.form
      variants={pageVariants}
      initial="initial"
      animate="animate"
      onSubmit={(e) => void handleSubmit(e)}
      className="max-w-xl space-y-4"
    >
      <Card title="Profile Settings">
        <div className="grid gap-3 sm:grid-cols-2">
          {(["name", "age", "gender", "height", "weight", "city", "state"] as const).map((field) => (
            <input
              key={field}
              className="input"
              placeholder={field.charAt(0).toUpperCase() + field.slice(1)}
              value={form[field]}
              onChange={(e) => setForm((f) => ({ ...f, [field]: e.target.value }))}
            />
          ))}
        </div>
        {profile && !profile.is_guest ? <p className="mt-3 text-sm muted">Email: {profile.email}</p> : null}
        {update.isError ? (
          <p className="mt-2 text-sm text-[#ff6b6b]">{getErrorMessage(update.error)}</p>
        ) : null}
        {update.isSuccess ? <p className="mt-2 text-sm text-[#06d6a0]">Profile updated</p> : null}
        <button type="submit" className="btn-primary mt-4" disabled={update.isPending}>
          {update.isPending ? "Saving..." : "Save Changes"}
        </button>
      </Card>
    </motion.form>
  );
}

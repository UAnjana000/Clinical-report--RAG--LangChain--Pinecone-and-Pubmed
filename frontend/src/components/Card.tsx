import type { ReactNode } from "react";

interface CardProps {
  title?: string;
  children: ReactNode;
  className?: string;
}

export function Card({ title, children, className = "" }: CardProps) {
  return (
    <div className={`card neon-glow ${className}`}>
      {title ? <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-[#00E5FF]">{title}</h3> : null}
      {children}
    </div>
  );
}

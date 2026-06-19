import { CLINICAL_DISCLAIMER } from "@/constants";

interface DisclaimerProps {
  prominent?: boolean;
  text?: string;
}

export function Disclaimer({ prominent = false, text = CLINICAL_DISCLAIMER }: DisclaimerProps) {
  return (
    <div
      className={`rounded-lg border px-4 py-3 text-sm leading-relaxed ${
        prominent
          ? "border-[#00FFFF]/50 bg-[#001a1a]/80 text-[#e8f7ff] neon-glow"
          : "border-[#00BFFF]/20 bg-black/40 text-[#9ec8d8]"
      }`}
    >
      {text}
    </div>
  );
}

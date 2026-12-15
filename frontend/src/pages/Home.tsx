import { Link } from "react-router-dom";
import { SAMPLE_LAB_REPORT_URL } from "@/constants";

const diagnosticErrorsStudy = "https://pubmed.ncbi.nlm.nih.gov/24742777/";
const medicalCitationsStudy = "https://www.nature.com/articles/s41467-025-58551-6";

export function Home() {
  return (
    <div className="mx-auto max-w-6xl space-y-5">
      <section className="rounded-2xl border border-[#00e5ff]/30 bg-linear-to-br from-[#0b2429] to-[#0a0a0a] px-6 py-8 sm:px-9 sm:py-11">
        <h2 className="max-w-3xl text-3xl font-semibold tracking-tight sm:text-5xl">
          Lab results deserve context
        </h2>
        <p className="mt-4 max-w-2xl text-base leading-relaxed text-[#b7d5df]">
          DeepCare extracts values from lab reports, checks them against reference ranges, and
          suggests follow-up questions and tests to discuss with a clinician. When evidence
          retrieval is configured, it can cite relevant PubMed research.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link to="/upload" className="btn-primary">Try the sample report</Link>
          <a href={SAMPLE_LAB_REPORT_URL} download className="btn-ghost">Download sample PDF</a>
        </div>
      </section>

      <div className="grid gap-5 lg:grid-cols-2">
        <section className="rounded-2xl border border-white/12 bg-[#0a0a0a] p-6 sm:p-8">
          <h2 className="text-xl font-semibold">Why diagnosis needs care</h2>
          <p className="mt-4 text-4xl font-semibold tracking-tight text-[#00e5ff]">≈12 million</p>
          <p className="mt-3 leading-relaxed muted">
            U.S. adults experience diagnostic errors in outpatient care each year, according to a
            2014 estimate.
          </p>
          <a className="mt-4 inline-block text-sm text-[#00e5ff] underline underline-offset-4" href={diagnosticErrorsStudy}>
            Read the BMJ Quality &amp; Safety study
          </a>
        </section>

        <section className="rounded-2xl border border-white/12 bg-[#0a0a0a] p-6 sm:p-8">
          <h2 className="text-xl font-semibold">Why sources matter</h2>
          <p className="mt-4 leading-relaxed muted">
            AI can cite medical papers that fail to support its claims. Researchers have measured
            this gap in AI-generated medical answers. How often it contributes to real-world
            misdiagnosis remains uncertain.
          </p>
          <a className="mt-4 inline-block text-sm text-[#00e5ff] underline underline-offset-4" href={medicalCitationsStudy}>
            Read the Nature Communications study
          </a>
        </section>
      </div>
    </div>
  );
}

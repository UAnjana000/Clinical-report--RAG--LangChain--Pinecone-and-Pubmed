import { useCallback, useState } from "react";

interface UploadCardProps {
  onUpload: (file: File, title: string) => void;
  isUploading?: boolean;
}

export function UploadCard({ onUpload, isUploading = false }: UploadCardProps) {
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [dragOver, setDragOver] = useState(false);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) setFile(dropped);
  }, []);

  return (
    <div className="card space-y-4">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        className={`rounded-xl border border-dashed p-8 text-center transition ${
          dragOver ? "border-[#00FFFF] bg-[#00FFFF]/5" : "border-[#00BFFF]/30"
        }`}
      >
        <p className="mb-2 text-[#00E5FF]">Drop PDF, JPG, or PNG here</p>
        <label className="btn-primary inline-block cursor-pointer">
          Choose file
          <input
            type="file"
            accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
            className="hidden"
            onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          />
        </label>
        {file ? <p className="mt-3 text-sm muted">{file.name}</p> : null}
      </div>
      <input
        className="input"
        placeholder="Report title (e.g. Annual Panel)"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />
      <button
        type="button"
        className="btn-primary w-full disabled:opacity-50"
        disabled={!file || !title.trim() || isUploading}
        onClick={() => file && onUpload(file, title.trim())}
      >
        {isUploading ? "Uploading..." : "Upload & Parse"}
      </button>
    </div>
  );
}

import { useRef, useState } from "react";

export function FileUploader({
  onUpload,
  isUploading,
  accept = "image/*",
}: {
  onUpload: (file: File) => void;
  isUploading: boolean;
  accept?: string;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [selected, setSelected] = useState<File | null>(null);

  return (
    <div className="uploader">
      <div className="row">
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          style={{ flex: 1 }}
          onChange={(e) => setSelected(e.target.files?.[0] ?? null)}
        />
        <button
          className="btn"
          disabled={!selected || isUploading}
          onClick={() => selected && onUpload(selected)}
        >
          {isUploading ? "Uploading…" : "Upload file"}
        </button>
      </div>
      {selected && (
        <p className="small muted" style={{ marginBottom: 0 }}>
          Выбран файл: {selected.name} ({Math.round(selected.size / 1024)} KB)
        </p>
      )}
    </div>
  );
}

import { ClipboardEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Image as ImageIcon, Loader2, Paperclip, Plus, X } from "lucide-react";

interface NoteAttachmentProps {
  onAttach: (dataUrls: string[]) => void;
  images: string[];
  disabled?: boolean;
  label?: string;
  compact?: boolean;
}

const ALLOWED_MIMES = new Set(["image/jpeg", "image/png", "image/webp"]);
const MAX_IMAGE_BYTES = 5 * 1024 * 1024; // Aligned with backend MAX_IMAGE_BYTES = 5 MB
const MAX_PAGES = 6;

function buildStableImageKeys(images: string[]): string[] {
  const seen = new Map<string, number>();
  return images.map((src) => {
    const fingerprint = `${src.length}:${src.slice(0, 28)}:${src.slice(-24)}`;
    const count = seen.get(fingerprint) ?? 0;
    seen.set(fingerprint, count + 1);
    return `${fingerprint}#${count}`;
  });
}

/**
 * Multi-page handwritten note attachment.
 * Compresses images to <= 1280px JPEG @ 0.82 quality and preserves page order (P1 -> P6).
 * Supports file picker (gallery or camera) and clipboard screenshot paste.
 */
export function NoteAttachment({
  onAttach,
  images,
  disabled,
  label = "Attach handwritten pages (or paste screenshot)",
  compact = true,
}: NoteAttachmentProps) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [processing, setProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const imageKeys = useMemo(() => buildStableImageKeys(images), [images]);

  const compressImage = useCallback((file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => {
        const img = new Image();
        img.onload = () => {
          const maxDim = 1280;
          let { width, height } = img;
          if (width > maxDim || height > maxDim) {
            const scale = maxDim / Math.max(width, height);
            width = Math.round(width * scale);
            height = Math.round(height * scale);
          }
          const canvas = document.createElement("canvas");
          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext("2d");
          if (!ctx) {
            reject(new Error("Canvas not supported"));
            return;
          }
          ctx.drawImage(img, 0, 0, width, height);
          resolve(canvas.toDataURL("image/jpeg", 0.82));
        };
        img.onerror = () => reject(new Error("Corrupted or unreadable image file"));
        img.src = String(reader.result || "");
      };
      reader.onerror = () => reject(new Error("Failed to read image file"));
      reader.readAsDataURL(file);
    });
  }, []);

  const handleFiles = useCallback(
    async (files: FileList | File[]) => {
      if (disabled || processing) return;
      const arr = Array.from(files).filter((f) => ALLOWED_MIMES.has(f.type));
      if (arr.length === 0) {
        setError("Only JPEG, PNG, and WebP images are accepted.");
        return;
      }
      if (images.length + arr.length > MAX_PAGES) {
        setError(`Maximum ${MAX_PAGES} handwritten pages allowed.`);
        return;
      }
      if (arr.some((f) => f.size > MAX_IMAGE_BYTES)) {
        setError("Each image must be under 5 MB (auto-downscaled to ≤ 1280px JPEG).");
        return;
      }
      setError(null);
      setProcessing(true);
      try {
        const compressed: string[] = [];
        for (const f of arr) {
          compressed.push(await compressImage(f));
        }
        onAttach([...images, ...compressed]);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Failed to process image");
      } finally {
        setProcessing(false);
      }
    },
    [compressImage, disabled, images, onAttach, processing],
  );

  // Global clipboard paste support for screenshots/images (ignores plain-text pastes)
  useEffect(() => {
    if (disabled || processing) return;
    const handleWindowPaste = (e: globalThis.ClipboardEvent) => {
      const items = e.clipboardData?.items;
      if (!items) return;
      const pastedImages: File[] = [];
      for (let i = 0; i < items.length; i++) {
        const item = items[i];
        if (item.kind === "file" && ALLOWED_MIMES.has(item.type)) {
          const file = item.getAsFile();
          if (file) pastedImages.push(file);
        }
      }
      if (pastedImages.length > 0) {
        e.preventDefault();
        void handleFiles(pastedImages);
      }
    };
    window.addEventListener("paste", handleWindowPaste);
    return () => {
      window.removeEventListener("paste", handleWindowPaste);
    };
  }, [disabled, processing, handleFiles]);

  const handleContainerPaste = useCallback(
    (e: ClipboardEvent<HTMLDivElement>) => {
      if (disabled || processing) return;
      const files = Array.from(e.clipboardData.files).filter((f) => ALLOWED_MIMES.has(f.type));
      if (files.length > 0) {
        e.preventDefault();
        e.stopPropagation();
        void handleFiles(files);
      }
    },
    [disabled, processing, handleFiles],
  );

  const removeAt = useCallback(
    (index: number) => {
      onAttach(images.filter((_, i) => i !== index));
    },
    [images, onAttach],
  );

  if (images.length > 0) {
    return (
      <div className="flex flex-wrap items-center gap-1.5" onPaste={handleContainerPaste}>
        {images.map((img, i) => (
          <div key={imageKeys[i]} className="relative">
            <img
              src={img}
              alt={`Page ${i + 1}`}
              className={`rounded-lg border border-[#e8b84b]/30 object-cover ${compact ? "h-10 w-10" : "h-14 w-14"}`}
            />
            <span className="absolute bottom-0 left-0 rounded-tl-lg rounded-br-lg bg-[#05050b]/85 px-1 py-0.5 text-[8px] font-bold text-[#e8b84b]">
              P{i + 1}
            </span>
            <button
              type="button"
              onClick={() => removeAt(i)}
              disabled={disabled}
              className="absolute -right-1.5 -top-1.5 grid h-4 w-4 place-items-center rounded-full bg-rose-500 text-white shadow transition hover:bg-rose-400 disabled:opacity-40 cursor-pointer"
              aria-label={`Remove page ${i + 1}`}
            >
              <X className="h-2.5 w-2.5" />
            </button>
          </div>
        ))}
        <input
          ref={fileRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          multiple
          className="hidden"
          onChange={(e) => {
            if (e.target.files) void handleFiles(e.target.files);
            e.target.value = "";
          }}
        />
        <button
          type="button"
          onClick={() => fileRef.current?.click()}
          disabled={disabled || processing || images.length >= MAX_PAGES}
          className={`grid place-items-center rounded-lg border border-dashed border-[#e8b84b]/35 bg-[#e8b84b]/[0.05] text-[#e8b84b]/80 transition hover:border-[#e8b84b]/65 hover:bg-[#e8b84b]/[0.1] disabled:opacity-40 cursor-pointer ${compact ? "h-10 w-10" : "h-14 w-14"}`}
          title="Add another page (or paste screenshot, ≤ 5 MB)"
          aria-label="Add another handwritten page"
        >
          {processing ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Plus className="h-4 w-4" />}
        </button>
        <span className="text-[10px] text-[#f3efe4]/45">
          {images.length}/{MAX_PAGES} · Paste or upload (≤ 5 MB)
        </span>
        {error && (
          <p role="alert" className="w-full text-[10px] text-rose-300">
            {error}
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="inline-flex items-center gap-1.5" onPaste={handleContainerPaste}>
      <input
        ref={fileRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        multiple
        className="hidden"
        onChange={(e) => {
          if (e.target.files) void handleFiles(e.target.files);
          e.target.value = "";
        }}
      />
      <button
        type="button"
        onClick={() => fileRef.current?.click()}
        disabled={disabled || processing}
        className={`btn-ghost grid shrink-0 place-items-center rounded-xl text-xs transition disabled:opacity-40 cursor-pointer ${compact ? "h-[42px] w-[42px]" : "px-3 py-2"}`}
        title={label}
        aria-label={label}
      >
        {processing ? (
          <Loader2 className="h-4 w-4 animate-spin text-[#e8b84b]" />
        ) : compact ? (
          <Paperclip className="h-4 w-4 text-[#e8b84b]" />
        ) : (
          <span className="inline-flex items-center gap-1.5">
            <ImageIcon className="h-3.5 w-3.5 text-[#e8b84b]" />
            <span>{label}</span>
          </span>
        )}
      </button>
      {error && (
        <p role="alert" className="text-[10px] text-rose-300">
          {error}
        </p>
      )}
    </div>
  );
}

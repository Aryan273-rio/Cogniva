import { useEffect, useRef } from "react";
import "./toast.css";

const AUTO_CLOSE_MS = 5000;

/**
 * Pop-up notice shown at the top of the screen.
 * `notice` is { id, type: "error" | "success", text } or null.
 */
export default function Toast({ notice, onClose }) {
  const closeRef = useRef(onClose);
  closeRef.current = onClose;

  useEffect(() => {
    if (!notice) return undefined;
    const timer = setTimeout(() => closeRef.current(), AUTO_CLOSE_MS);
    return () => clearTimeout(timer);
  }, [notice]);

  if (!notice) return null;

  const isError = notice.type === "error";

  return (
    <div
      key={notice.id}
      className={`toast toast-${notice.type}`}
      role={isError ? "alert" : "status"}
      aria-live={isError ? "assertive" : "polite"}
    >
      <p className="toast-text">{notice.text}</p>
      <button type="button" className="toast-close" onClick={() => closeRef.current()} aria-label="Dismiss">
        ×
      </button>
    </div>
  );
}

/**
 * Turns whatever the backend sent into readable text.
 * FastAPI sends `detail` as a string for our own errors, and as a list for
 * validation errors (e.g. a badly formed email), so both are handled.
 */
export function getErrorText(error, fallback) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  if (Array.isArray(detail) && detail.length) {
    return detail.map((item) => item?.msg).filter(Boolean).join(" ") || fallback;
  }
  return fallback;
}

export function makeNotice(type, text) {
  return { id: Date.now() + Math.random(), type, text };
}   
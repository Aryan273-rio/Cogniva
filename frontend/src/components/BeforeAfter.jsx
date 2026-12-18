import { useRef, useState } from "react";
import "./before-after.css";

/**
 * Two panels with a draggable divider. Drag with a mouse or finger,
 * or focus the handle and use the left and right arrow keys.
 */
export default function BeforeAfter({ before, after }) {
  const [position, setPosition] = useState(50);
  const boxRef = useRef(null);
  const dragging = useRef(false);

  function setFromClientX(clientX) {
    const rect = boxRef.current.getBoundingClientRect();
    const percent = ((clientX - rect.left) / rect.width) * 100;
    setPosition(Math.min(100, Math.max(0, percent)));
  }

  function handlePointerDown(event) {
    dragging.current = true;
    event.currentTarget.setPointerCapture(event.pointerId);
    setFromClientX(event.clientX);
  }

  function handlePointerMove(event) {
    if (dragging.current) setFromClientX(event.clientX);
  }

  function handlePointerUp() {
    dragging.current = false;
  }

  function handleKeyDown(event) {
    if (event.key === "ArrowLeft") {
      event.preventDefault();
      setPosition((p) => Math.max(0, p - 5));
    }
    if (event.key === "ArrowRight") {
      event.preventDefault();
      setPosition((p) => Math.min(100, p + 5));
    }
  }

  return (
    <div
      ref={boxRef}
      className="ba"
      onPointerDown={handlePointerDown}
      onPointerMove={handlePointerMove}
      onPointerUp={handlePointerUp}
      onPointerCancel={handlePointerUp}
    >
      <div className="ba-panel ba-after">{after}</div>

      <div className="ba-panel ba-before" style={{ clipPath: `inset(0 ${100 - position}% 0 0)` }}>
        {before}
      </div>

      <div
        className="ba-handle"
        style={{ left: `${position}%` }}
        role="slider"
        tabIndex={0}
        aria-label="Compare before and after"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.round(position)}
        onKeyDown={handleKeyDown}
      />

      <span className="ba-label ba-label-before">Before</span>
      <span className="ba-label ba-label-after">After</span>
    </div>
  );
}
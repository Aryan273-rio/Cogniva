import { useRef, useState } from "react";
import "./effects.css";

const MAX_TILT_DEG = 7;

/**
 * A card that tilts toward the mouse pointer and shows a soft highlighter glare.
 * Touch and reduced-motion users get a normal, flat card.
 */
export default function TiltCard({ children, className = "" }) {
  const ref = useRef(null);
  const [tilt, setTilt] = useState({ transform: "" });
  const [glare, setGlare] = useState({ x: 50, y: 50, visible: false });

  const reduceMotion = () =>
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function handlePointerMove(event) {
    if (event.pointerType !== "mouse" || reduceMotion()) return;

    const rect = ref.current.getBoundingClientRect();
    const px = (event.clientX - rect.left) / rect.width;
    const py = (event.clientY - rect.top) / rect.height;

    const rotateX = (0.5 - py) * MAX_TILT_DEG * 2;
    const rotateY = (px - 0.5) * MAX_TILT_DEG * 2;

    setTilt({
      transform: `perspective(1000px) rotateX(${rotateX.toFixed(2)}deg) rotateY(${rotateY.toFixed(2)}deg)`,
    });
    setGlare({ x: px * 100, y: py * 100, visible: true });
  }

  function handlePointerLeave() {
    setTilt({ transform: "" });
    setGlare((g) => ({ ...g, visible: false }));
  }

  return (
    <div
      ref={ref}
      className={`tilt-card ${className}`}
      style={tilt}
      onPointerMove={handlePointerMove}
      onPointerLeave={handlePointerLeave}
    >
      <div
        className="tilt-glare"
        aria-hidden="true"
        style={{
          opacity: glare.visible ? 1 : 0,
          background: `radial-gradient(circle at ${glare.x}% ${glare.y}%, rgba(233, 194, 92, .16), transparent 55%)`,
        }}
      />
      <div className="tilt-content">{children}</div>
    </div>
  );
}
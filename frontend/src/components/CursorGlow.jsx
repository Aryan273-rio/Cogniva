import { useEffect, useRef } from "react";
import "./effects.css";

/**
 * A soft highlighter light that follows the mouse with a slight lag,
 * so it feels like a lamp being moved across the page.
 * Off for touch screens and reduced-motion users.
 */
export default function CursorGlow() {
  const ref = useRef(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const noPointer = window.matchMedia("(hover: none), (pointer: coarse)").matches;
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (noPointer || reduceMotion) return;

    let targetX = -1000;
    let targetY = -1000;
    let x = targetX;
    let y = targetY;
    let frame;

    const onMove = (event) => {
      targetX = event.clientX;
      targetY = event.clientY;
    };

    const tick = () => {
      x += (targetX - x) * 0.12;
      y += (targetY - y) * 0.12;
      el.style.transform = `translate3d(${x - 230}px, ${y - 230}px, 0)`;
      frame = requestAnimationFrame(tick);
    };

    window.addEventListener("pointermove", onMove, { passive: true });
    frame = requestAnimationFrame(tick);

    return () => {
      window.removeEventListener("pointermove", onMove);
      cancelAnimationFrame(frame);
    };
  }, []);

  return <div ref={ref} className="cursor-glow" aria-hidden="true" />;
}
import { useEffect, useRef } from "react";
import "./dither.css";

// 4x4 Bayer matrix, scaled to 0..1. Used as the threshold for each pixel.
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map((v) => (v + 0.5) / 16);
const FRAME_MS = 1000 / 24;
const SPEED = 0.35;

/**
 * An animated, pixel-style dither field. The pointer lifts the pattern nearby.
 * Pauses when off screen, and draws one still frame for reduced-motion users.
 */
export default function DitherBackground() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const parent = canvas.parentElement;
    const ctx = canvas.getContext("2d");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const touch = window.matchMedia("(hover: none), (pointer: coarse)").matches;
    const cell = touch ? 10 : 7;

    let width = 0;
    let height = 0;
    let cols = 0;
    let rows = 0;
    let frame = null;
    let last = 0;
    let onScreen = true;
    const pointer = { x: -9999, y: -9999 };

    function resize() {
        const rect = parent.getBoundingClientRect();
        width = rect.width;
        height = rect.height;
        canvas.width = Math.max(1, Math.round(width));
        canvas.height = Math.max(1, Math.round(height));
        cols = Math.ceil(width / cell);
        rows = Math.ceil(height / cell);
    }

    function draw(time) {
        ctx.clearRect(0, 0, width, height);
        let lastBucket = -1;

        for (let j = 0; j < rows; j++) {
            for (let i = 0; i < cols; i++) {
                const x = i * cell;
                const y = j * cell;

                let v = 0.5 + 0.5 * Math.sin(x * 0.012 + time) * Math.cos(y * 0.015 - time * 0.7);
                v = v * 0.6 + 0.2 * Math.sin((x + y) * 0.008 + time * 0.4) + 0.2;

                const dx = x - pointer.x;
                const dy = y - pointer.y;
                v += 0.7 * Math.exp(-(dx * dx + dy * dy) / (2 * 140 * 140));
                v = Math.min(1, Math.max(0, v));

                if (v > BAYER[(j & 3) * 4 + (i & 3)]) {
                    const bucket = Math.round(v * 6);
                    if (bucket !== lastBucket) {
                        ctx.fillStyle = `rgba(237, 229, 210, ${(0.05 + 0.04 * bucket).toFixed(2)})`;
                        lastBucket = bucket;
                    }
                    ctx.fillRect(x, y, cell - 1, cell - 1);
                }
            }
        }
    }

    function loop(now) {
        frame = null;
        if (!onScreen) return;
        if (now - last >= FRAME_MS) {
            last = now;
            draw(now / 1000 * SPEED);
        }
        frame = requestAnimationFrame(loop);
    }

    function start() {
        if (frame || reduceMotion || !onScreen) return;
        frame = requestAnimationFrame(loop);
    }

    function handlePointer(event) {
        const rect = canvas.getBoundingClientRect();
        pointer.x = event.clientX - rect.left;
        pointer.y = event.clientY - rect.top;
    }

    function handleLeave() {
        pointer.x = -9999;
        pointer.y = -9999;
    }

    resize();
    draw(0);

    const resizeObserver = new ResizeObserver(() => {
        resize();
        if (reduceMotion) draw(0);
    });
    resizeObserver.observe(parent);

    const visibility = new IntersectionObserver(([entry]) => {
        onScreen = entry.isIntersecting;
        if (onScreen) start();
    });
    visibility.observe(parent);

    if (!touch) {
        parent.addEventListener("pointermove", handlePointer, { passive: true });
        parent.addEventListener("pointerleave", handleLeave);
    }

    start();

    return () => {
        if (frame) cancelAnimationFrame(frame);
        resizeObserver.disconnect();
        visibility.disconnect();
        parent.removeEventListener("pointermove", handlePointer);
        parent.removeEventListener("pointerleave", handleLeave);
    };
  }, []);

  return <canvas ref={canvasRef} className="dither" aria-hidden="true" />;
}
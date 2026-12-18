import { useEffect } from "react";
import "./card-effects.css";

const CARD_SELECTOR = [
    ".card",
    ".document-card",
    ".analytics-card",
    ".flashcard",
    ".question-card",
    ".bookmark-card",
    ".score-card",
    ".summary-card",
    ".study-card",
].join(", ");

const VARIABLES = ["--mx", "--my", "--rx", "--ry"];

/**
 * One listener for the whole app. The card under the pointer gets a light
 * that follows the cursor, and tilts slightly. Cards that already use
 * TiltCard are left alone, and the effect is off for touch screens and
 * reduced-motion users.
 */
export default function CardEffects() {
    useEffect(() => {
        const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        const touch = window.matchMedia("(hover: none), (pointer: coarse)").matches;
        if (reduceMotion || touch) return undefined;

        let current = null;

        function clear(el) {
            if (!el) return;
            el.classList.remove("is-spot");
            VARIABLES.forEach((name) => el.style.removeProperty(name));
        }

        function handleMove(event) {
            const target = event.target instanceof Element ? event.target : null;
            const card = target ? target.closest(CARD_SELECTOR) : null;
            const usable = card && !card.closest(".tilt-card") ? card : null;

            if (current && current !== usable) {
                clear(current);
                current = null;
            }
            if (!usable) return;

            if (!current) {
                current = usable;
                current.classList.add("is-spot");
            }

            const rect = usable.getBoundingClientRect();
            const px = (event.clientX - rect.left) / rect.width;
            const py = (event.clientY - rect.top) / rect.height;

            usable.style.setProperty("--mx", `${(px * 100).toFixed(1)}%`);
            usable.style.setProperty("--my", `${(py * 100).toFixed(1)}%`);
            usable.style.setProperty("--rx", `${((0.5 - py) * 6).toFixed(2)}deg`);
            usable.style.setProperty("--ry", `${((px - 0.5) * 6).toFixed(2)}deg`);
        }

        document.addEventListener("pointermove", handleMove, { passive: true });

        return () => {
            document.removeEventListener("pointermove", handleMove);
            clear(current);
            current = null;
        };
    }, []);

    return null;
}
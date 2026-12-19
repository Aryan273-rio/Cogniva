import ReactMarkdown from "react-markdown";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import "./rich-text.css";

// Models often write \( ... \) and \[ ... \] for maths.
// Convert them to the $ form that remark-math understands.
function normaliseMath(text) {
    return (text || "")
        .replace(/\\\[([\s\S]*?)\\\]/g, (_, body) => `$$${body}$$`)
        .replace(/\\\(([\s\S]*?)\\\)/g, (_, body) => `$${body}$`);
}

/**
 * Renders Markdown and LaTeX. Raw HTML in the text is not rendered.
 */
export default function RichText({ text, className = "" }) {
    return (
        <div className={`rich-text ${className}`}>
            <ReactMarkdown
                remarkPlugins={[remarkMath]}
                rehypePlugins={[rehypeKatex]}
            >
                {normaliseMath(text)}
            </ReactMarkdown>
        </div>
    );
}
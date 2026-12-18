import { useState } from "react";
import { Link } from "react-router-dom";
import UploadDemo from "../components/UploadDemo";
import TiltCard from "../components/TiltCard";
import BeforeAfter from "../components/BeforeAfter";
import DitherBackground from "../components/DitherBackground";
import "./home.css";

const steps = [
    {
        title: "Upload your notes",
        text: "Add a PDF from a lecture, a textbook chapter or your own notes.",
    },
    {
        title: "Generate study material",
        text: "Get a structured summary, a quiz, flashcards and an AI tutor that answers from your document.",
    },
    {
        title: "Practise and track",
        text: "Take the quiz, review what you missed, and see your scores improve on the Analytics page.",
    },
];

const features = [
    { title: "Summaries", text: "Key points, definitions and exam tips pulled out of long documents." },
    { title: "Quizzes", text: "Multiple-choice questions generated from your material, scored on submit." },
    { title: "Flashcards", text: "Question and answer cards for quick revision, and bookmark the ones you want to keep." },
    { title: "AI tutor", text: "Ask a question about your document and get an answer from that document only." },
    { title: "Analytics", text: "Quiz scores, averages and recent attempts, so you know where to focus." },
    { title: "Study history", text: "Every document, quiz and bookmark stays in one place for later." },
];

const sampleQuestion = {
    question: "Which molecule do mitochondria produce as the cell's main energy currency?",
    options: ["Glucose", "ATP", "Oxygen", "DNA"],
    answer: "ATP",
    explanation: "Mitochondria make ATP through cellular respiration.",
};

function QuizPreview() {
    const [picked, setPicked] = useState(null);

    function pick(option) {
        if (picked) return;
        setPicked(option);
    }

    const isRight = picked === sampleQuestion.answer;

    return (
        <div className="quiz-preview">
            <p className="quiz-preview-question">{sampleQuestion.question}</p>
            <div className="quiz-preview-options">
                {sampleQuestion.options.map((option) => {
                    let state = "";
                    if (picked) {
                        if (option === sampleQuestion.answer) state = "is-correct";
                        else if (option === picked) state = "is-wrong";
                    }
                    return (
                        <button
                            key={option}
                            type="button"
                            className={`quiz-preview-option ${state}`}
                            onClick={() => pick(option)}
                            disabled={!!picked}
                        >
                            {option}
                        </button>
                    );
                })}
            </div>
            <p className="quiz-preview-note" aria-live="polite">
                {picked
                    ? `${isRight ? "Correct." : "Not quite."} ${sampleQuestion.explanation}`
                    : "Pick an answer to see the explanation."}
            </p>
        </div>
    );
}

function Home() {
    return (
        <div className="home">
            <section className="home-hero">
                <DitherBackground />
                <div className="home-hero-copy">
                    <h1>Welcome to Cogniva</h1>
                    <p className="home-lede">Your AI-powered study workspace.</p>
                    <p>
                        Upload notes, generate summaries, take quizzes, track your study sessions and
                        analyze your performance.
                    </p>
                    <div className="home-actions">
                        <Link to="/register">
                            <button>Get Started</button>
                        </Link>
                        <Link to="/login" className="home-secondary">
                            I already have an account
                        </Link>
                    </div>
                </div>

                <div className="home-hero-demo">
                    <TiltCard>
                        <UploadDemo />
                    </TiltCard>
                </div>
            </section>

            <section className="home-band">
                <h2>From notes to memory</h2>
                <p className="home-intro">Three steps, one document at a time.</p>
                <ol className="home-steps">
                    {steps.map((step) => (
                        <li key={step.title}>
                            <h3>{step.title}</h3>
                            <p>{step.text}</p>
                        </li>
                    ))}
                </ol>
            </section>

            <section className="home-band">
                <h2>See the difference</h2>
                <p className="home-intro">Drag the handle. Messy notes on the left, a study-ready summary on the right.</p>
                <BeforeAfter
                    before={
                        <div className="ba-notes">
                            {"mitochondria = powerhouse?? \n"}
                            {"ATP... respiration, glycolysis first?\n"}
                            {"krebs cycle (check slides)\n"}
                            {"inner membrane - folds? cristae\n"}
                            {"exam prob. see p.12 "}
                            <mark>importance??</mark>
                        </div>
                    }
                    after={
                        <div>
                            <h3>Summary</h3>
                            <ul>
                                <li><b>Mitochondria</b> produce most of the cell's ATP.</li>
                                <li><b>Cellular respiration</b> runs in stages, including glycolysis and the Krebs cycle.</li>
                                <li><b>Cristae</b> are the folds of the inner membrane that increase surface area.</li>
                                <li><b>Exam tip:</b> know where each stage of respiration happens.</li>
                            </ul>
                        </div>
                    }
                />
            </section>

            <section className="home-band">
                <h2>Try a question</h2>
                <p className="home-intro">A sample from the kind of quiz Cogniva writes.</p>
                <QuizPreview />
            </section>

            <section className="home-band">
                <h2>Everything your notes need</h2>
                <p className="home-intro">Each tool works from the document you uploaded.</p>
                <div className="home-features">
                    {features.map((feature) => (
                        <div key={feature.title} className="home-feature">
                            <h3>{feature.title}</h3>
                            <p>{feature.text}</p>
                        </div>
                    ))}
                </div>
            </section>
        </div>
    );
}

export default Home;
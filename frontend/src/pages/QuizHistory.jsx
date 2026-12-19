import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import api from "../services/api";
import RichText from "../components/RichText";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./features.css";

function formatDate(value) {
    return new Date(value).toLocaleString(undefined, {
        day: "numeric",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
    });
}

function QuizHistory() {
    const { documentId } = useParams();
    const navigate = useNavigate();

    const [attempts, setAttempts] = useState([]);
    const [documentName, setDocumentName] = useState("");
    const [loading, setLoading] = useState(true);
    const [openId, setOpenId] = useState(null);
    const [notice, setNotice] = useState(null);

    useEffect(() => {
        load();
    }, [documentId]);

    async function load() {
        try {
            const [historyResponse, documentResponse] = await Promise.all([
                api.get(`/quiz/history/${documentId}`),
                api.get(`/documents/${documentId}`),
            ]);
            setAttempts(historyResponse.data.attempts);
            setDocumentName(documentResponse.data.filename);
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to load quiz history.")));
        } finally {
            setLoading(false);
        }
    }

    async function practise() {
        try {
            const response = await api.post(`/quiz/practice/${documentId}`, {});
            navigate(`/quiz/${response.data.quiz_id}`);
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to create a practice quiz.")));
        }
    }

    return (
        <div className="features-page">
            <Toast notice={notice} onClose={() => setNotice(null)} />

            <Link className="back-link" to={`/documents/${documentId}`}>
                ← Back to document
            </Link>

            <div className="features-header">
                <div>
                    <h1>Quiz history</h1>
                    {documentName && <p>{documentName}</p>}
                </div>
                <button onClick={() => navigate(`/documents/${documentId}`)}>
                    Take a new quiz
                </button>
                <button onClick={practise}>
                    Practise weak topics
                </button>
            </div>

            {loading && <p>Loading history...</p>}

            {!loading && attempts.length === 0 && (
                <div className="empty-state">
                    <h2>No attempts yet</h2>
                    <p>Take a quiz on this document. Your questions and answers will be saved here.</p>
                    <button onClick={() => navigate(`/documents/${documentId}`)}>
                        Go to document
                    </button>
                </div>
            )}

            <div className="attempt-list">
                {attempts.map((attempt, index) => {
                    const isOpen = openId === attempt.attempt_id;

                    return (
                        <article key={attempt.attempt_id} className="attempt-card">
                            <div className="attempt-summary">
                                <div>
                                    <span className="attempt-number">
                                        Attempt {attempts.length - index}
                                    </span>
                                    <span className="attempt-date">
                                        {formatDate(attempt.submitted_at)}
                                    </span>
                                </div>
                                <div className="attempt-score">
                                    <strong>{attempt.score} / {attempt.total}</strong>
                                    <span>{attempt.percentage}%</span>
                                </div>
                                <button
                                    type="button"
                                    onClick={() => setOpenId(isOpen ? null : attempt.attempt_id)}
                                >
                                    {isOpen ? "Hide answers" : "Review answers"}
                                </button>
                            </div>

                            {isOpen && (
                                <ol className="review-list">
                                    {attempt.results.map((result, questionIndex) => (
                                        <li
                                            key={questionIndex}
                                            className={`review-item ${result.is_correct ? "is-correct" : "is-wrong"}`}
                                        >
                                            <span className="review-topic">{result.topic || "General"}</span>
                                            <RichText text={result.question} className="review-question" />
                                            <p>
                                                <span>Your answer:</span> {result.student_answer}
                                            </p>
                                            {!result.is_correct && (
                                                <p>
                                                    <span>Correct answer:</span> {result.correct_answer}
                                                </p>
                                            )}
                                        </li>
                                    ))}
                                </ol>
                            )}
                        </article>
                    );
                })}
            </div>
        </div>
    );
}

export default QuizHistory;
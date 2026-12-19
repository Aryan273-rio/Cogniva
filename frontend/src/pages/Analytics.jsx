import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../services/api";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./features.css";

function Analytics() {
    const navigate = useNavigate();

    const [analytics, setAnalytics] = useState(null);
    const [loading, setLoading] = useState(true);
    const [practising, setPractising] = useState(null);
    const [notice, setNotice] = useState(null);

    useEffect(() => {
        fetchAnalytics();
    }, []);

    async function fetchAnalytics() {
        try {
            const response = await api.get("/analytics");
            setAnalytics(response.data);
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to load analytics.")));
        } finally {
            setLoading(false);
        }
    }

    async function practise(documentId, topic) {
        const key = `${documentId}-${topic}`;
        setPractising(key);
        try {
            const response = await api.post(
                `/quiz/practice/${documentId}`,
                topic ? { topic } : {}
            );
            navigate(`/quiz/${response.data.quiz_id}`);
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to create a practice quiz.")));
            setPractising(null);
        }
    }

    if (loading) {
        return (
            <div className="analytics-page features-page">
                <h2>Loading analytics...</h2>
            </div>
        );
    }

    if (!analytics) {
        return (
            <div className="analytics-page features-page">
                <Toast notice={notice} onClose={() => setNotice(null)} />
                <h2>Analytics are unavailable right now.</h2>
            </div>
        );
    }

    return (
        <div className="analytics-page features-page">
            <Toast notice={notice} onClose={() => setNotice(null)} />

            <div className="features-header">
                <div>
                    <h1>Learning analytics</h1>
                    <p>Track your study progress and quiz performance.</p>
                </div>
                <Link to="/dashboard">
                    <button>Back to dashboard</button>
                </Link>
            </div>

            <div className="analytics-grid">
                <div className="analytics-card">
                    <h2>Documents</h2>
                    <h1>{analytics.total_documents}</h1>
                    <p>Uploaded PDFs</p>
                </div>
                <div className="analytics-card">
                    <h2>Quizzes</h2>
                    <h1>{analytics.total_quizzes}</h1>
                    <p>Generated quizzes</p>
                </div>
                <div className="analytics-card">
                    <h2>Attempts</h2>
                    <h1>{analytics.quizzes_attempted}</h1>
                    <p>Total attempts</p>
                </div>
                <div className="analytics-card">
                    <h2>Average</h2>
                    <h1>{analytics.average_score}%</h1>
                    <p>Average score</p>
                </div>
            </div>

            <div className="analytics-summary">
                <div className="summary-card">
                    <h2>Highest score</h2>
                    <div className="summary-value success">{analytics.highest_score}%</div>
                </div>
                <div className="summary-card">
                    <h2>Lowest score</h2>
                    <div className="summary-value danger">{analytics.lowest_score}%</div>
                </div>
            </div>

            <div className="analytics-progress">
                <h2>Overall performance</h2>
                <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${analytics.average_score}%` }} />
                </div>
            </div>

            <section className="topic-section">
                <h2>Weak topics</h2>
                {analytics.weak_topics.length === 0 ? (
                    <p className="topic-note">
                        {analytics.quizzes_attempted === 0
                            ? "Take a quiz to see which topics need more practice."
                            : "No weak topics. You are above 70% on every topic so far."}
                    </p>
                ) : (
                    <>
                        <p className="topic-note">
                            Topics where you answered under 70% correctly. Practise one to get a quiz on just that topic.
                        </p>
                        <div className="weak-list">
                            {analytics.weak_topics.map((item) => {
                                const key = `${item.document_id}-${item.topic}`;
                                return (
                                    <div key={key} className="weak-item">
                                        <div className="weak-item-info">
                                            <strong>{item.topic}</strong>
                                            <span>{item.document_name}</span>
                                        </div>
                                        <div className="weak-item-score">
                                            <strong>{item.accuracy}%</strong>
                                            <span>{item.correct} of {item.total} correct</span>
                                        </div>
                                        <button
                                            type="button"
                                            disabled={practising !== null}
                                            onClick={() => practise(item.document_id, item.topic)}
                                        >
                                            {practising === key ? "Creating..." : "Practise this topic"}
                                        </button>
                                    </div>
                                );
                            })}
                        </div>
                    </>
                )}
            </section>

            {analytics.topics.length > 0 && (
                <section className="topic-section">
                    <h2>All topics</h2>
                    <table className="topic-table">
                        <thead>
                            <tr>
                                <th>Topic</th>
                                <th>Accuracy</th>
                                <th>Correct</th>
                            </tr>
                        </thead>
                        <tbody>
                            {analytics.topics.map((item) => (
                                <tr key={item.topic}>
                                    <td>{item.topic}</td>
                                    <td>{item.accuracy}%</td>
                                    <td>{item.correct} of {item.total}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </section>
            )}

            <section className="recent-attempts">
                <h2>Recent quiz attempts</h2>
                {analytics.recent_attempts.length === 0 ? (
                    <div className="empty-state">
                        <h3>No quiz attempts yet.</h3>
                    </div>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Document</th>
                                <th>Score</th>
                                <th>Percentage</th>
                            </tr>
                        </thead>
                        <tbody>
                            {analytics.recent_attempts.map((attempt, index) => (
                                <tr key={index}>
                                    <td>{attempt.document_name}</td>
                                    <td>{attempt.score} / {attempt.total}</td>
                                    <td>{attempt.percentage}%</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </section>
        </div>
    );
}

export default Analytics;
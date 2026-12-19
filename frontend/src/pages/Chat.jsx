import { useEffect, useRef, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../services/api";
import RichText from "../components/RichText";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./features.css";

function formatDate(value) {
    return new Date(value).toLocaleDateString(undefined, {
        day: "numeric",
        month: "short",
    });
}

function Chat() {
    const { documentId } = useParams();
    const navigate = useNavigate();

    const [sessions, setSessions] = useState([]);
    const [activeId, setActiveId] = useState(null);
    const [messages, setMessages] = useState([]);
    const [question, setQuestion] = useState("");
    const [loading, setLoading] = useState(false);
    const [ready, setReady] = useState(false);
    const [notice, setNotice] = useState(null);
    const threadEnd = useRef(null);

    useEffect(() => {
        loadSessions();
    }, [documentId]);

    useEffect(() => {
        threadEnd.current?.scrollIntoView({ behavior: "smooth", block: "end" });
    }, [messages, loading]);

    async function loadSessions() {
        try {
            const response = await api.get(`/chat/${documentId}/sessions`);
            const list = response.data.sessions;
            setSessions(list);
            if (list.length > 0) {
                await openSession(list[0].id);
            }
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to load chats.")));
        } finally {
            setReady(true);
        }
    }

    async function refreshSessions() {
        const response = await api.get(`/chat/${documentId}/sessions`);
        setSessions(response.data.sessions);
    }

    async function openSession(id) {
        try {
            const response = await api.get(`/chat/session/${id}`);
            setActiveId(id);
            setMessages(response.data.messages);
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to open this chat.")));
        }
    }

    async function createSession() {
        const response = await api.post(`/chat/${documentId}/sessions`);
        const created = response.data;
        setSessions((previous) => [created, ...previous]);
        setActiveId(created.id);
        setMessages([]);
        return created.id;
    }

    async function startNewChat() {
        try {
            await createSession();
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to start a new chat.")));
        }
    }

    async function deleteSession(id) {
        if (!window.confirm("Delete this chat? This cannot be undone.")) return;

        try {
            await api.delete(`/chat/session/${id}`);
            const remaining = sessions.filter((item) => item.id !== id);
            setSessions(remaining);

            if (id === activeId) {
                setActiveId(null);
                setMessages([]);
                if (remaining.length > 0) {
                    await openSession(remaining[0].id);
                }
            }
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Unable to delete this chat.")));
        }
    }

    async function sendMessage(event) {
        event.preventDefault();

        const text = question.trim();
        if (!text || loading) return;

        setQuestion("");
        setLoading(true);
        setMessages((previous) => [...previous, { role: "user", content: text }]);

        try {
            const sessionId = activeId || (await createSession());

            const response = await api.post(
                `/chat/session/${sessionId}/messages`,
                { question: text }
            );

            setMessages((previous) => [...previous, { role: "ai", content: response.data.answer }]);
            await refreshSessions();
        } catch (error) {
            // Put the question back so the student can try again
            setMessages((previous) => previous.slice(0, -1));
            setQuestion(text);
            setNotice(makeNotice("error", getErrorText(error, "Unable to get an answer.")));
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="chat-shell">
            <Toast notice={notice} onClose={() => setNotice(null)} />

            <aside className="chat-sidebar">
                <div className="chat-sidebar-actions">
                    <button type="button" onClick={startNewChat}>
                        New chat
                    </button>
                    <button
                        type="button"
                        className="back-link"
                        onClick={() => navigate(`/documents/${documentId}`)}
                    >
                        ← Back to document
                    </button>
                </div>

                <div className="chat-sidebar-list">
                    {ready && sessions.length === 0 && (
                        <p className="chat-sidebar-empty">No chats yet. Ask a question to start one.</p>
                    )}

                    {sessions.map((item) => (
                        <div
                            key={item.id}
                            className={`chat-session ${item.id === activeId ? "is-active" : ""}`}
                        >
                            <button
                                type="button"
                                className="chat-session-open"
                                onClick={() => openSession(item.id)}
                            >
                                <span className="chat-session-title">{item.title}</span>
                                <span className="chat-session-date">{formatDate(item.updated_at)}</span>
                            </button>
                            <button
                                type="button"
                                className="chat-session-delete"
                                aria-label="Delete chat"
                                onClick={() => deleteSession(item.id)}
                            >
                                ×
                            </button>
                        </div>
                    ))}
                </div>
            </aside>

            <section className="chat-main">
                <header className="chat-main-header">
                    <h1>AI Tutor</h1>
                </header>

                <div className="chat-thread">
                    {ready && messages.length === 0 && (
                        <div className="chat-empty">
                            <h3>Ask anything about your document.</h3>
                            <p>Try one of these:</p>
                            <ul>
                                <li>Summarise the main idea of this chapter</li>
                                <li>Explain the key terms with examples</li>
                                <li>What are the most important formulas?</li>
                            </ul>
                        </div>
                    )}

                    {messages.map((message, index) =>
                        message.role === "user" ? (
                            <div key={index} className="user-message">
                                <strong>You</strong>
                                <p>{message.content}</p>
                            </div>
                        ) : (
                            <div key={index} className="ai-message">
                                <strong>Cogniva AI</strong>
                                <RichText text={message.content} />
                            </div>
                        )
                    )}

                    {loading && (
                        <div className="ai-message">
                            <strong>Cogniva AI</strong>
                            <p>Thinking...</p>
                        </div>
                    )}

                    <div ref={threadEnd} />
                </div>

                <form className="chat-form" onSubmit={sendMessage}>
                    <input
                        type="text"
                        placeholder="Ask a question..."
                        value={question}
                        onChange={(event) => setQuestion(event.target.value)}
                    />
                    <button type="submit" disabled={loading || !question.trim()}>
                        Send
                    </button>
                </form>
            </section>
        </div>
    );
}

export default Chat;
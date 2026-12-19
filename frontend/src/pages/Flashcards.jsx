import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../services/api";
import RichText from "../components/RichText";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./features.css";

function Flashcards() {
    const { documentId } = useParams();
    const navigate = useNavigate();

    const [flashcards, setFlashcards] = useState([]);
    const [current, setCurrent] = useState(0);
    const [showAnswer, setShowAnswer] = useState(false);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [saved, setSaved] = useState([]);
    const [showSaved, setShowSaved] = useState(false);
    const [saving, setSaving] = useState(false);
    const [notice, setNotice] = useState(null);

    useEffect(() => {
        loadFlashcards();
        loadSaved();
    }, [documentId]);

    async function loadFlashcards() {
        try {
            const response = await api.get(`/flashcards/${documentId}`);
            setFlashcards(response.data.flashcards);
        } catch {
            try {
                const response = await api.post(`/flashcards/generate/${documentId}`);
                setFlashcards(response.data.flashcards);
            } catch (generateError) {
                setError(
                    generateError.response?.data?.detail ||
                    "Unable to load flashcards."
                );
            }
        } finally {
            setLoading(false);
        }
    }

    async function loadSaved() {
        try {
            const response = await api.get(`/flashcards/${documentId}/saved`);
            setSaved(response.data.saved);
        } catch {
            setSaved([]);
        }
    }

    const savedIndexes = new Set(saved.map((item) => item.index));
    const isSaved = savedIndexes.has(current);

    async function toggleSave() {
        setSaving(true);
        try {
            if (isSaved) {
                await api.delete(`/flashcards/${documentId}/saved/${current}`);
            } else {
                await api.post(`/flashcards/${documentId}/saved/${current}`);
            }
            await loadSaved();
        } catch (saveError) {
            setNotice(makeNotice("error", getErrorText(saveError, "Unable to update saved cards.")));
        } finally {
            setSaving(false);
        }
    }

    async function removeSaved(index) {
        try {
            await api.delete(`/flashcards/${documentId}/saved/${index}`);
            await loadSaved();
        } catch (removeError) {
            setNotice(makeNotice("error", getErrorText(removeError, "Unable to remove this card.")));
        }
    }

    function openSavedCard(index) {
        setCurrent(index);
        setShowAnswer(false);
        setShowSaved(false);
    }

    function nextCard() {
        if (current < flashcards.length - 1) {
            setCurrent(current + 1);
            setShowAnswer(false);
        }
    }

    function previousCard() {
        if (current > 0) {
            setCurrent(current - 1);
            setShowAnswer(false);
        }
    }

    if (loading) {
        return (
            <div className="features-page">
                <h2>Loading flashcards...</h2>
            </div>
        );
    }

    if (error) {
        return (
            <div className="features-page">
                <h2>{error}</h2>
            </div>
        );
    }

    const card = flashcards[current];

    return (
        <div className="features-page">
            <Toast notice={notice} onClose={() => setNotice(null)} />

            <div className="features-header">
                <div>
                    <h1>Flashcards</h1>
                    {flashcards.length > 0 && (
                        <p>Card {current + 1} of {flashcards.length}</p>
                    )}
                </div>
                <button onClick={() => navigate(`/documents/${documentId}`)}>
                    Back
                </button>
            </div>

            {flashcards.length === 0 ? (
                <p className="flashcard-empty">No flashcards were generated for this document.</p>
            ) : (
                <>
                    <div
                        className="flashcard"
                        onClick={() => setShowAnswer(!showAnswer)}
                    >
                        {!showAnswer ? (
                            <>
                                <h2>Question</h2>
                                <RichText text={card.question} className="flashcard-text" />
                                <span>Click to reveal answer</span>
                            </>
                        ) : (
                            <>
                                <h2>Answer</h2>
                                <RichText text={card.answer} className="flashcard-text" />
                                <span>Click to hide answer</span>
                            </>
                        )}
                    </div>

                    <div className="flashcard-buttons">
                        <button onClick={previousCard} disabled={current === 0}>
                            Previous
                        </button>
                        <button onClick={nextCard} disabled={current === flashcards.length - 1}>
                            Next
                        </button>
                    </div>

                    <div className="flashcard-actions">
                        <button onClick={toggleSave} disabled={saving}>
                            {saving ? "Saving..." : isSaved ? "Remove from saved" : "Save card"}
                        </button>
                        <button onClick={() => navigate(`/study/${documentId}`)}>
                            Study Mode
                        </button>
                        <button onClick={() => setShowSaved(!showSaved)}>
                            {showSaved ? "Hide saved cards" : `Saved cards (${saved.length})`}
                        </button>
                    </div>

                    {showSaved && (
                        <section className="saved-panel">
                            <h2>Saved cards</h2>
                            {saved.length === 0 ? (
                                <p className="flashcard-empty">
                                    You have not saved any cards yet. Use "Save card" while you study.
                                </p>
                            ) : (
                                <div className="saved-list">
                                    {saved.map((item) => (
                                        <article key={item.index} className="saved-card">
                                            <span className="saved-card-label">Card {item.index + 1}</span>
                                            <RichText text={item.question} />
                                            <RichText text={item.answer} />
                                            <div className="saved-card-actions">
                                                <button onClick={() => openSavedCard(item.index)}>
                                                    Open
                                                </button>
                                                <button onClick={() => removeSaved(item.index)}>
                                                    Remove
                                                </button>
                                            </div>
                                        </article>
                                    ))}
                                </div>
                            )}
                        </section>
                    )}
                </>
            )}
        </div>
    );
}

export default Flashcards;
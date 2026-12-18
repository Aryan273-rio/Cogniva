import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import Toast, { getErrorText, makeNotice } from "../components/Toast";
import "./pages.css";

function UploadDocument() {
    const navigate = useNavigate();

    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [notice, setNotice] = useState(null);
    const [dragging, setDragging] = useState(false);

    // Store selected file
    function handleFileChange(event) {
        setFile(event.target.files[0]);
    }

    // Accept a PDF dropped onto the box
    function handleDrop(event) {
        event.preventDefault();
        setDragging(false);

        const dropped = event.dataTransfer.files[0];
        if (dropped) {
            setFile(dropped);
            setNotice(null);
        }
    }

    // Upload PDF
    async function handleUpload(event) {
        event.preventDefault();

        if (!file) {
            setNotice(makeNotice("error", "Please select a PDF."));
            return;
        }

        try {
            setLoading(true);
            setNotice(null);

            const formData = new FormData();
            formData.append("file", file);

            const response = await api.post("/documents/upload", formData, {
                headers: {
                    "Content-Type": "multipart/form-data",
                },
            });

            setNotice(makeNotice("success", response.data.message));

            // Go to Documents page after upload
            setTimeout(() => {
                navigate("/documents");
            }, 1200);
        } catch (error) {
            setNotice(makeNotice("error", getErrorText(error, "Upload failed")));
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="upload-layout">
            <Toast notice={notice} onClose={() => setNotice(null)} />

            <div>
                <h1>Upload Study Material</h1>
                <p>Upload your PDF notes and generate AI summaries.</p>

                <form onSubmit={handleUpload} className="upload-form">
                    <div
                        className={`upload-dropzone ${dragging ? "is-dragging" : ""}`}
                        onDragOver={(event) => {
                            event.preventDefault();
                            setDragging(true);
                        }}
                        onDragLeave={() => setDragging(false)}
                        onDrop={handleDrop}
                    >
                        <input type="file" accept=".pdf" onChange={handleFileChange} />
                        <p className="upload-dropzone-hint">
                            {dragging ? "Drop the PDF here" : "Or drag a PDF into this box"}
                        </p>
                    </div>

                    {file && (
                        <div className="selected-file">
                            Selected File
                            <br />
                            <strong>{file.name}</strong>
                        </div>
                    )}

                    <button type="submit" disabled={loading}>
                        {loading ? "Uploading..." : "Upload PDF"}
                    </button>
                </form>
            </div>

            <aside className="upload-aside">
                <h2>What happens next</h2>
                <ol>
                    <li>
                        <b>1</b>
                        <span>The text is read from your PDF.</span>
                    </li>
                    <li>
                        <b>2</b>
                        <span>The document is saved to your account.</span>
                    </li>
                    <li>
                        <b>3</b>
                        <span>Open it to generate a summary, quiz or flashcards.</span>
                    </li>
                </ol>

                <div className="upload-limits">
                    <div>
                        <strong>10 MB</strong>
                        <span>maximum size</span>
                    </div>
                    <div>
                        <strong>300</strong>
                        <span>pages at most</span>
                    </div>
                    <div>
                        <strong>Text</strong>
                        <span>PDFs only</span>
                    </div>
                </div>
            </aside>
        </div>
    );
}

export default UploadDocument;
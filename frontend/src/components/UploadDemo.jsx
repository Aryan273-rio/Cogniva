import "./upload-demo.css";

/**
 * A looping, decorative preview of the app's core flow:
 * drop a PDF, watch it upload, then read the AI summary.
 * The summary text is an example, not a real document.
 */
export default function UploadDemo() {
  return (
    <div className="ud" aria-hidden="true">
      <div className="ud-head">
        <span>Upload</span>
        <span className="ud-status">
          <span className="s1">Uploading</span>
          <span className="s2">Summarising</span>
          <span className="s3">Ready</span>
        </span>
      </div>

      <div className="ud-drop">
        <span className="ud-empty">Drop a PDF here</span>
        <div className="ud-file">
          <span className="ud-file-icon">PDF</span>
          <span className="ud-file-name">
            <strong>Biology_chapter4.pdf</strong>
            <span>2.4 MB · 18 pages</span>
          </span>
        </div>
      </div>

      <div className="ud-progress">
        <div className="ud-progress-fill" />
      </div>

      <div className="ud-summary">
        <span className="ud-summary-title">AI summary</span>
        <p className="ud-line l1">
          <b>Mitochondria</b> produce most of the cell's energy.
        </p>
        <p className="ud-line l2">
          They make <b>ATP</b> through cellular respiration.
        </p>
        <p className="ud-line l3">
          Know the <b>inner membrane</b> and the <b>Krebs cycle</b> for the exam.
        </p>
      </div>
    </div>
  );
}
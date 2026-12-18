import { Link } from "react-router-dom";
import TiltCard from "../components/TiltCard";
import CursorGlow from "../components/CursorGlow";

const actions = [
    {
        title: "📄 Upload Notes",
        text: "Upload PDF study material for AI-powered learning.",
        to: "/upload",
        label: "Upload PDF",
    },
    {
        title: "📚 Documents",
        text: "View, summarize and manage all your uploaded documents.",
        to: "/documents",
        label: "View Documents",
    },
    {
        title: "🤖 AI Summary",
        text: "Generate concise AI summaries from your study material.",
        to: "/documents",
        label: "Generate Summary",
    },
    {
        title: "📊 Analytics",
        text: "Track quiz scores, study progress and overall performance.",
        to: "/analytics",
        label: "View Analytics",
    },
];

function Dashboard() {
    return (
        <div className="container">
            <CursorGlow />
            <h1>Welcome to Cogniva</h1>
            <p>Your AI powered study workspace</p>

            <div className="cards">
                {actions.map((action) => (
                    <TiltCard key={action.to + action.label} className="card">
                        <h2>{action.title}</h2>
                        <p>{action.text}</p>
                        <Link to={action.to}>
                            <button>{action.label}</button>
                        </Link>
                    </TiltCard>
                ))}
            </div>
        </div>
    );
}

export default Dashboard;
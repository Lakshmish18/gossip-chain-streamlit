"""Injected CSS for THE GOSSIP CHAIN Streamlit UI."""

GOSSIP_THEME_CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,600;0,9..40,700;1,9..40,400&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">

<style>
    :root {
        --bg-deep: #0f0c1f;
        --bg-card: #1b1533;
        --bg-card-hover: #241d42;
        --accent-violet: #a78bfa;
        --accent-pink: #f472b6;
        --accent-cyan: #22d3ee;
        --accent-mint: #34d399;
        --accent-amber: #fbbf24;
        --text-main: #f3f4f6;
        --text-muted: #9ca3af;
        --border-glow: rgba(167, 139, 250, 0.35);
    }

    html, body, [class*="css"]  {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: linear-gradient(145deg, #0f0c1f 0%, #1a1033 40%, #0d1829 100%);
        color: var(--text-main);
    }

    /* Main column breathing room */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1100px;
    }

    .gossip-hero {
        text-align: center;
        padding: 1.5rem 1rem 2rem;
        animation: heroFade 1.1s ease-out;
    }

    @keyframes heroFade {
        from { opacity: 0; transform: translateY(12px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .gossip-title {
        font-size: clamp(1.85rem, 4vw, 2.65rem);
        font-weight: 700;
        background: linear-gradient(90deg, var(--accent-cyan), var(--accent-violet), var(--accent-pink));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 0.04em;
        margin-bottom: 0.35rem;
        animation: titlePulse 3.5s ease-in-out infinite;
    }

    @keyframes titlePulse {
        0%, 100% { filter: brightness(1); }
        50% { filter: brightness(1.08); }
    }

    .gossip-tagline {
        color: var(--text-muted);
        font-size: 1.05rem;
        max-width: 36rem;
        margin: 0 auto;
        line-height: 1.55;
    }

    .section-divider {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin: 2rem 0 1.25rem;
        animation: dividerIn 0.8s ease-out both;
    }

    .section-divider hr {
        flex: 1;
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--border-glow), transparent);
    }

    .section-divider span {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.2em;
        color: var(--accent-cyan);
        white-space: nowrap;
    }

    @keyframes dividerIn {
        from { opacity: 0; transform: translateX(-8px); }
        to { opacity: 1; transform: translateX(0); }
    }

    .card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }

    .friend-card {
        background: linear-gradient(155deg, var(--bg-card) 0%, #151028 100%);
        border: 1px solid var(--border-glow);
        border-radius: 16px;
        padding: 1.1rem 1.25rem;
        box-shadow: 0 12px 40px rgba(0,0,0,0.35);
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        animation: cardPop 0.65s ease-out both;
        min-height: 120px;
    }

    .friend-card:nth-child(1) { animation-delay: 0.05s; }
    .friend-card:nth-child(2) { animation-delay: 0.12s; }
    .friend-card:nth-child(3) { animation-delay: 0.19s; }
    .friend-card:nth-child(4) { animation-delay: 0.26s; }
    .friend-card:nth-child(5) { animation-delay: 0.33s; }

    @keyframes cardPop {
        from { opacity: 0; transform: translateY(16px) scale(0.98); }
        to { opacity: 1; transform: translateY(0) scale(1); }
    }

    .friend-card:hover {
        transform: translateY(-4px);
        border-color: rgba(244, 114, 182, 0.5);
        box-shadow: 0 16px 48px rgba(167, 139, 250, 0.15);
    }

    .friend-card h3 {
        margin: 0 0 0.4rem;
        font-size: 1.08rem;
        color: var(--text-main);
    }

    .friend-card p {
        margin: 0;
        font-size: 0.9rem;
        color: var(--text-muted);
        line-height: 1.45;
    }

    .friend-badge {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        font-weight: 500;
        padding: 0.2rem 0.5rem;
        border-radius: 999px;
        margin-bottom: 0.55rem;
        letter-spacing: 0.06em;
    }

    .badge-lara { background: rgba(251, 191, 36, 0.2); color: var(--accent-amber); }
    .badge-sara { background: rgba(52, 211, 153, 0.2); color: var(--accent-mint); }
    .badge-dan { background: rgba(244, 114, 182, 0.2); color: var(--accent-pink); }
    .badge-fen { background: rgba(34, 211, 238, 0.2); color: var(--accent-cyan); }
    .badge-raj { background: rgba(167, 139, 250, 0.25); color: var(--accent-violet); }

    .chain-flow {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 0.35rem 0.6rem;
        margin: 1.25rem 0;
        padding: 1rem 1.25rem;
        background: rgba(27, 21, 51, 0.65);
        border-radius: 14px;
        border: 1px dashed rgba(167, 139, 250, 0.4);
        animation: fadeFlow 1s ease-out;
    }

    @keyframes fadeFlow {
        from { opacity: 0; }
        to { opacity: 1; }
    }

    .chain-node {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        padding: 0.45rem 0.75rem;
        border-radius: 10px;
        background: linear-gradient(135deg, #2d2650, #1e1a3a);
        border: 1px solid rgba(167, 139, 250, 0.35);
        color: var(--accent-cyan);
    }

    .chain-arrow {
        color: var(--accent-pink);
        font-weight: 700;
        font-size: 1.1rem;
        user-select: none;
    }

    .story-box {
        background: linear-gradient(120deg, rgba(34, 211, 238, 0.08), rgba(167, 139, 250, 0.1));
        border-left: 4px solid var(--accent-violet);
        border-radius: 0 12px 12px 0;
        padding: 1rem 1.25rem;
        margin: 1rem 0 1.5rem;
        color: var(--text-main);
        line-height: 1.6;
    }

    .lock-panel {
        text-align: center;
        padding: 2rem 1.5rem;
        border-radius: 20px;
        background: linear-gradient(180deg, #1b1533 0%, #120e24 100%);
        border: 1px solid rgba(244, 114, 182, 0.35);
        box-shadow: 0 20px 60px rgba(0,0,0,0.45);
        animation: lockFloat 4s ease-in-out infinite;
    }

    @keyframes lockFloat {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-5px); }
    }

    .lock-icon {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
        filter: drop-shadow(0 0 12px rgba(244, 114, 182, 0.5));
    }

    .success-glow {
        animation: successPulse 2s ease-in-out infinite;
    }

    @keyframes successPulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.35); }
        50% { box-shadow: 0 0 24px 4px rgba(52, 211, 153, 0.2); }
    }

    div[data-testid="stMarkdownContainer"] code {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Sidebar polish */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #141020 0%, #0f0c1a 100%);
        border-right: 1px solid rgba(167, 139, 250, 0.2);
    }
</style>
"""

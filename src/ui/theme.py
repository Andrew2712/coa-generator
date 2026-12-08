import streamlit as st


def apply_theme():
    st.markdown(
        """
        <style>
        :root {
            --coa-navy: #172B4D;
            --coa-blue: #2563EB;
            --coa-blue-dark: #1D4ED8;
            --coa-green: #15803D;
            --coa-green-dark: #166534;
            --coa-green-soft: #F0FDF4;
            --coa-muted: #64748B;
            --coa-border: #E2E8F0;
            --coa-surface: #FFFFFF;
            --coa-canvas: #F4F7FB;
        }
        [data-testid="stAppViewContainer"] { background: var(--coa-canvas); }
        [data-testid="stHeader"] { background: rgba(244,247,251,.92); }
        section.main > div.block-container {
            max-width: 1180px;
            padding: 2rem 2.25rem 4rem;
        }
        html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }
        h1, h2, h3, label, p { color: var(--coa-navy); }
        h2 { font-size: 1.28rem !important; font-weight: 700 !important; letter-spacing: -.02em; margin: 1.5rem 0 .25rem !important; }
        [data-testid="stCaptionContainer"] p { color: var(--coa-muted); line-height: 1.55; }

        .coa-hero {
            display: flex; align-items: center; gap: 1.1rem;
            padding: .2rem 0 1.25rem; margin: 0 0 1.35rem;
            background: transparent; border: 0; border-bottom: 1px solid var(--coa-border);
            border-radius: 0; box-shadow: none;
        }
        .coa-brand-mark {
            width: 58px; height: 58px; flex: 0 0 58px; display: grid; place-items: center;
            color: white; background: linear-gradient(145deg, #2563EB, #1746A2);
            border-radius: 17px; font-weight: 800; font-size: 1.1rem; letter-spacing: -.04em;
            box-shadow: 0 7px 15px rgba(37,99,235,.22);
        }
        .coa-eyebrow { color: var(--coa-blue); font-size: .69rem; font-weight: 800; letter-spacing: .13em; margin-bottom: .3rem; }
        .coa-title { color: var(--coa-navy); font-size: clamp(1.55rem, 3vw, 2.1rem); font-weight: 750; letter-spacing: -.045em; line-height: 1.12; margin: 0; }
        .coa-subtitle { color: var(--coa-muted); font-size: .94rem; margin: .42rem 0 0; line-height: 1.5; }
        .coa-hero-tag { margin-left: auto; white-space: nowrap; color: #475569; background: #F1F5F9; border: 1px solid #E2E8F0; border-radius: 999px; padding: .48rem .72rem; font-size: .73rem; font-weight: 700; }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--coa-surface); border-color: var(--coa-border) !important;
            border-radius: 16px !important; box-shadow: 0 5px 18px rgba(23,43,77,.045);
        }
        .coa-section-title { color: var(--coa-navy); font-size: 1.02rem; font-weight: 750; margin: 0 0 .22rem; }
        .coa-section-help { color: var(--coa-muted); font-size: .84rem; line-height: 1.5; margin: 0 0 .8rem; }
        .coa-upload-icon { display: inline-grid; place-items: center; width: 36px; height: 36px; margin-right: .6rem; color: var(--coa-blue); background: #EFF6FF; border-radius: 11px; font-size: 1.1rem; vertical-align: middle; }
        [data-testid="stFileUploaderDropzone"] { min-height: 120px; background: #F8FAFF; border: 1.5px dashed #A8BFEF; border-radius: 14px; transition: border-color .18s ease, background .18s ease; }
        [data-testid="stFileUploaderDropzone"]:hover { background: #F1F6FF; border-color: var(--coa-blue); }
        [data-testid="stFileUploaderDropzoneInstructions"] { color: #475569; }
        /* Center the empty upload control, with the file limits below it. */
        [data-testid="stFileUploaderDropzone"]:has(> [data-testid="stFileUploaderDropzoneInstructions"]) {
            display: grid;
            grid-template-rows: 1fr auto 1fr;
            grid-template-columns: minmax(0, 1fr);
            justify-items: center;
            gap: 0;
        }
        [data-testid="stFileUploaderDropzone"]:has(> [data-testid="stFileUploaderDropzoneInstructions"]) > :is(button, :has(> button)) {
            grid-row: 2;
        }
        [data-testid="stFileUploaderDropzone"] > [data-testid="stFileUploaderDropzoneInstructions"] {
            grid-row: 3;
            align-self: start;
            text-align: center;
            padding-top: .25rem;
        }
        [data-testid="stFileUploaderDropzone"] button { color: var(--coa-blue) !important; border-color: #B8CCF5 !important; border-radius: 9px !important; font-weight: 650 !important; }

        .coa-status {
            display: flex; align-items: center; gap: .8rem; padding: .95rem 1.05rem;
            background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 14px;
            color: #166534; margin: .7rem 0 1.25rem;
        }
        .coa-status-dot { width: 10px; height: 10px; flex: 0 0 10px; border-radius: 50%; background: #22C55E; box-shadow: 0 0 0 4px #DCFCE7; }
        .coa-status-title { color: #166534; font-weight: 750; font-size: .92rem; }
        .coa-status-detail { color: #4B7258; font-size: .8rem; margin-top: .12rem; }

        [data-testid="stExpander"] {
            background: #fff; border: 1px solid var(--coa-border); border-radius: 15px;
            box-shadow: 0 4px 14px rgba(23,43,77,.04); margin: .72rem 0;
            overflow: hidden; transition: border-color .18s ease, box-shadow .18s ease;
        }
        [data-testid="stExpander"]:hover { border-color: #B8CCF5; box-shadow: 0 7px 20px rgba(23,43,77,.07); }
        [data-testid="stExpander"] details summary { padding: .85rem 1rem; color: var(--coa-navy); font-weight: 700; }
        [data-testid="stExpander"] details[open] summary { border-bottom: 1px solid #EEF2F7; }
        [data-testid="stExpander"] details > div { padding: .75rem 1rem 1rem; }

        [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input, [data-testid="stDateInput"] input {
            border-radius: 10px; border-color: #CBD5E1; color: var(--coa-navy); min-height: 2.7rem;
        }
        [data-testid="stTextInput"] input:focus, [data-testid="stNumberInput"] input:focus { border-color: var(--coa-blue); box-shadow: 0 0 0 2px rgba(37,99,235,.14); }
        [data-testid="stDataEditor"] { border: 1px solid var(--coa-border); border-radius: 12px; overflow: hidden; }
        [data-testid="stAlert"] { border-radius: 12px; }
        [data-testid="stButton"] button[kind="primary"] {
            min-height: 3rem; padding: .65rem 1.4rem; border-radius: 11px;
            background: var(--coa-blue); border: 1px solid var(--coa-blue);
            box-shadow: 0 5px 12px rgba(37,99,235,.18); font-weight: 700; letter-spacing: .01em;
            transition: transform .15s ease, background .15s ease, box-shadow .15s ease;
        }
        [data-testid="stButton"] button[kind="primary"]:hover { background: var(--coa-blue-dark); border-color: var(--coa-blue-dark); box-shadow: 0 8px 17px rgba(37,99,235,.25); transform: translateY(-1px); }
        [data-testid="stDownloadButton"] button {
            min-height: 2.7rem; border-radius: 10px; color: #fff;
            border: 1px solid var(--coa-green); background: var(--coa-green); font-weight: 700;
            box-shadow: 0 4px 10px rgba(21,128,61,.15);
            transition: background .15s ease, border-color .15s ease, box-shadow .15s ease, transform .15s ease;
        }
        [data-testid="stDownloadButton"] button:hover { color: #fff; background: var(--coa-green-dark); border-color: var(--coa-green-dark); box-shadow: 0 7px 15px rgba(21,128,61,.22); transform: translateY(-1px); }
        [data-testid="stDownloadButton"] button:focus-visible { outline: 3px solid #BBF7D0; outline-offset: 2px; }
        .coa-download-name { color: var(--coa-navy); font-weight: 700; font-size: .92rem; overflow-wrap: anywhere; }
        .coa-download-meta { color: var(--coa-muted); font-size: .78rem; margin-top: .2rem; }

        @media (max-width: 720px) {
            section.main > div.block-container { padding: 1.1rem 1rem 2.5rem; }
            .coa-hero { align-items: flex-start; padding: .2rem 0 1rem; gap: .8rem; }
            .coa-brand-mark { width: 46px; height: 46px; flex-basis: 46px; border-radius: 13px; font-size: .95rem; }
            .coa-hero-tag { display: none; }
            .coa-subtitle { font-size: .85rem; }
            [data-testid="stExpander"] details > div { padding: .7rem .75rem .9rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

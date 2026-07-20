from __future__ import annotations

import os
from html import escape

import streamlit as st
from dotenv import load_dotenv

from src.cv_reader import read_cv
from src.job_search import COUNTRIES, Job, external_search_urls, search_jobs
from src.matcher import JobMatch, rank_jobs

load_dotenv()
st.set_page_config(page_title="CareerMatch AI", page_icon="🎯", layout="wide")


def get_credential(name: str) -> str:
    """Read a hosted Streamlit secret first, then fall back to local .env."""
    try:
        hosted_value = st.secrets.get(name, "")
    except FileNotFoundError:
        hosted_value = ""
    return str(hosted_value or os.getenv(name, "")).strip()

st.markdown(
    """
    <style>
    :root { --ink:#20164a; --violet:#7146ff; --pink:#ff4fa3; --sun:#ffb02e; --aqua:#20c8c8; }
    .stApp {
        color: var(--ink);
        background:
          radial-gradient(circle at 8% 12%, rgba(255,79,163,.19), transparent 27rem),
          radial-gradient(circle at 91% 25%, rgba(32,200,200,.19), transparent 25rem),
          linear-gradient(145deg,#fff8fc 0%,#f5f2ff 48%,#effbfa 100%);
        background-attachment: fixed;
    }
    .block-container { max-width: 1180px; padding-top: 2rem; padding-bottom:4rem; }
    [data-testid="stSidebar"] { background:rgba(255,255,255,.76); backdrop-filter:blur(18px); border-right:1px solid rgba(113,70,255,.12); }
    .hero {
        position:relative; isolation:isolate; overflow:hidden; padding:clamp(2rem,5vw,4rem); border-radius:32px;
        color:white; background:linear-gradient(120deg,#382270 0%,#7146ff 42%,#ff4fa3 78%,#ff9c32 100%);
        background-size:220% 220%; margin-bottom:1.6rem; box-shadow:0 24px 65px rgba(87,50,185,.25);
        animation:heroGlow 9s ease infinite;
    }
    .hero::before,.hero::after { content:""; position:absolute; z-index:-1; border-radius:50%; filter:blur(2px); opacity:.55; }
    .hero::before { width:280px; height:280px; right:-60px; top:-120px; background:radial-gradient(circle,#74f4e5,transparent 66%); animation:floatOne 7s ease-in-out infinite; }
    .hero::after { width:220px; height:220px; left:38%; bottom:-150px; background:radial-gradient(circle,#ffd45f,transparent 68%); animation:floatTwo 8s ease-in-out infinite; }
    .spark { position:absolute; width:9px; height:9px; border-radius:50%; background:white; box-shadow:0 0 22px white; animation:twinkle 2.6s ease-in-out infinite; }
    .spark-one { top:22%; right:18%; } .spark-two { top:64%; right:8%; animation-delay:.8s; } .spark-three { top:18%; left:48%; animation-delay:1.5s; }
    .eyebrow { color:#d9fff7; font-size:.78rem; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
    .hero h1 { margin:.45rem 0 .8rem; font-size:clamp(2.3rem,6vw,4.7rem); line-height:.95; letter-spacing:-.055em; text-shadow:0 4px 24px rgba(34,15,76,.24); }
    .hero p { color:#fff9ff; max-width:720px; font-size:1.08rem; line-height:1.65; }
    [data-testid="stFileUploader"] { padding:.35rem; border-radius:25px; background:linear-gradient(120deg,rgba(113,70,255,.1),rgba(255,79,163,.08),rgba(32,200,200,.1)); }
    [data-testid="stFileUploaderDropzone"] { min-height:184px; border:2px dashed rgba(113,70,255,.48); border-radius:22px; background:rgba(255,255,255,.9); transition:transform .25s ease,box-shadow .25s ease,border-color .25s ease; }
    [data-testid="stFileUploaderDropzone"]:hover { transform:translateY(-3px); border-color:var(--pink); box-shadow:0 14px 35px rgba(113,70,255,.16); }
    [data-testid="stFileUploaderDropzone"]::before { content:"✦"; display:grid; place-items:center; width:46px; height:46px; margin-right:.8rem; flex:0 0 46px; border-radius:15px; color:white; font-size:1.3rem; background:linear-gradient(135deg,var(--violet),var(--pink)); box-shadow:0 8px 20px rgba(113,70,255,.22); }
    [data-testid="stFileUploaderDropzone"] button { color:white !important; border:0 !important; border-radius:12px !important; background:linear-gradient(105deg,var(--violet),var(--pink)) !important; font-weight:750 !important; box-shadow:0 8px 18px rgba(113,70,255,.2) !important; }
    [data-testid="stFileUploaderDropzone"] button:hover { color:white !important; transform:translateY(-1px); box-shadow:0 11px 23px rgba(255,79,163,.25) !important; }
    [data-testid="stFileUploaderDropzoneInstructions"] span { color:#34246b !important; font-weight:750; font-size:1rem; }
    [data-testid="stFileUploaderDropzoneInstructions"] small { color:#746b89 !important; }
    [data-testid="stFileUploaderFile"] { border-radius:15px; border:1px solid rgba(113,70,255,.16); background:white; }
    [data-testid="stVerticalBlockBorderWrapper"] { border-color:rgba(113,70,255,.18) !important; border-radius:24px !important; background:rgba(255,255,255,.78); box-shadow:0 12px 34px rgba(70,40,140,.07); }
    .section-kicker { display:inline-flex; align-items:center; gap:.4rem; padding:.32rem .7rem; border-radius:999px; color:#6b3fca; background:#eee8ff; font-size:.75rem; font-weight:800; letter-spacing:.08em; text-transform:uppercase; }
    .section-title { margin:.55rem 0 .2rem; color:#35226f; font-size:1.35rem; font-weight:850; }
    .section-copy { margin:0 0 .85rem; color:#716987; font-size:.92rem; }
    .stButton > button[kind="primary"] { border:0; color:white; font-weight:750; background:linear-gradient(100deg,var(--violet),var(--pink),var(--sun)); background-size:200% auto; box-shadow:0 10px 25px rgba(113,70,255,.24); transition:transform .2s ease,box-shadow .2s ease; animation:buttonShine 5s linear infinite; }
    .stButton > button[kind="primary"]:hover { transform:translateY(-2px) scale(1.01); box-shadow:0 15px 32px rgba(255,79,163,.28); }
    .stButton > button:not([kind="primary"]),
    [data-testid="stLinkButton"] a {
        color:#3a256f !important;
        background:rgba(255,255,255,.94) !important;
        border:1px solid rgba(113,70,255,.34) !important;
        box-shadow:0 7px 18px rgba(72,42,139,.08);
        font-weight:700;
        transition:transform .2s ease,box-shadow .2s ease,border-color .2s ease !important;
    }
    .stButton > button:not([kind="primary"]):hover,
    [data-testid="stLinkButton"] a:hover {
        color:#ffffff !important;
        background:linear-gradient(105deg,var(--violet),var(--pink)) !important;
        border-color:transparent !important;
        transform:translateY(-2px);
        box-shadow:0 12px 26px rgba(113,70,255,.22);
    }
    .stButton > button:not([kind="primary"]):focus-visible,
    [data-testid="stLinkButton"] a:focus-visible { outline:3px solid #20c8c8 !important; outline-offset:3px; }
    .job-card { position:relative; overflow:hidden; background:rgba(255,255,255,.9); border:1px solid rgba(113,70,255,.14); border-radius:22px; padding:1.35rem; margin:.9rem 0; box-shadow:0 12px 35px rgba(61,37,118,.08); transition:transform .25s ease,box-shadow .25s ease; animation:cardIn .5s ease both; }
    .job-card::before { content:""; position:absolute; inset:0 auto 0 0; width:5px; background:linear-gradient(var(--aqua),var(--violet),var(--pink)); }
    .job-card:hover { transform:translateY(-4px); box-shadow:0 20px 44px rgba(79,45,153,.14); }
    .job-top { display:flex; align-items:flex-start; justify-content:space-between; gap:1rem; }
    .job-title { font-size:1.2rem; font-weight:800; color:#35226f; }
    .meta { color:#716987; margin:.25rem 0 .8rem; }
    .score { min-width:76px; text-align:center; border-radius:16px; padding:.6rem; color:white; font-weight:850; background:linear-gradient(135deg,var(--violet),var(--pink)); box-shadow:0 8px 20px rgba(113,70,255,.2); }
    .tag { display:inline-block; margin:.2rem .2rem .2rem 0; padding:.28rem .6rem; border-radius:999px; background:linear-gradient(110deg,#dffbf4,#ece7ff); color:#3a3171; font-size:.78rem; border:1px solid rgba(32,200,200,.18); }
    .missing { background:linear-gradient(110deg,#fff0dc,#ffe5ef); color:#8b3e55; border-color:rgba(255,79,163,.16); }
    .salary { margin:.7rem 0; font-weight:750; color:#40326f; }
    .note { color:#756f85; font-size:.82rem; }
    @keyframes heroGlow { 0%,100%{background-position:0% 50%} 50%{background-position:100% 50%} }
    @keyframes floatOne { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(-35px,35px) scale(1.12)} }
    @keyframes floatTwo { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-32px)} }
    @keyframes twinkle { 0%,100%{opacity:.25;transform:scale(.65)} 50%{opacity:1;transform:scale(1.25)} }
    @keyframes buttonShine { to{background-position:200% center} }
    @keyframes cardIn { from{opacity:0;transform:translateY(12px)} to{opacity:1;transform:translateY(0)} }
    @media (prefers-reduced-motion:reduce) { *,*::before,*::after { animation:none !important; transition:none !important; } }
    @media (max-width:640px) { .hero{border-radius:24px;padding:2rem 1.4rem}.spark{display:none}.job-top{gap:.55rem}.score{min-width:68px} }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """<section class="hero"><i class="spark spark-one"></i><i class="spark spark-two"></i><i class="spark spark-three"></i>
    <div class="eyebrow">✦ Private, local CV analysis</div><h1>Find work<br>that fits.</h1>
    <p>Upload your CV, discover current jobs, compare your evidence with each role, and see transparent salary information before you apply.</p></section>""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Search settings")
    country_name = st.selectbox("Country", list(COUNTRIES))
    country_code, currency_code, currency_symbol = COUNTRIES[country_name]
    keywords = st.text_input("Target role or keywords", placeholder="Python developer")
    location = st.text_input("Location", placeholder="Singapore")
    result_count = st.slider("Jobs to compare", 5, 30, 15, 5)
    st.caption("Live listings use Adzuna. Indeed and LinkedIn open as external searches; they are not scraped.")

left, right = st.columns([1.1, .9], gap="large")
with left:
    st.subheader("1 · Add your CV")
    st.caption("Your document stays on this computer and is used only for matching.")
    cv_upload = st.file_uploader("Upload your CV", type=["pdf", "docx", "txt"], help="Accepted formats: PDF, Word document, or plain text")
with right:
    st.subheader("2 · Find matching jobs")
    st.write("Your CV is processed locally. Search credentials remain in your local `.env` file.")
    find_clicked = st.button("Find my best matches", type="primary", use_container_width=True)

search_links = external_search_urls(keywords, location)
link_cols = st.columns(2)
link_cols[0].link_button("Search on Indeed ↗", search_links["Indeed"], use_container_width=True)
link_cols[1].link_button("Search on LinkedIn ↗", search_links["LinkedIn"], use_container_width=True)

st.write("")
with st.container(border=True):
    st.markdown(
        """<div class="section-kicker">⚡ No API key needed</div>
        <div class="section-title">Quick job comparison</div>
        <p class="section-copy">Paste any job description from Indeed, LinkedIn, or a company careers page and compare it privately with your uploaded CV.</p>""",
        unsafe_allow_html=True,
    )
    manual_left, manual_right = st.columns(2, gap="medium")
    with manual_left:
        manual_title = st.text_input("Job title", key="manual_title", placeholder="e.g. Data Analyst")
    with manual_right:
        manual_company = st.text_input("Company", key="manual_company", placeholder="e.g. Acme")
    manual_description = st.text_area(
        "Job description",
        height=190,
        placeholder="Paste the responsibilities, skills, and requirements here…",
    )
    manual_clicked = st.button("Compare with my CV →", type="primary", use_container_width=True)


def get_cv() -> str:
    if cv_upload is None:
        raise ValueError("Upload your CV first.")
    return read_cv(cv_upload.name, cv_upload.getvalue())


def salary_text(match: JobMatch) -> str:
    if match.salary_min is None and match.salary_max is None:
        return match.salary_label
    low = match.salary_min if match.salary_min is not None else match.salary_max
    high = match.salary_max if match.salary_max is not None else match.salary_min
    return f"{currency_symbol}{low:,.0f}–{currency_symbol}{high:,.0f} {currency_code} · {match.salary_label}"


def render_match(match: JobMatch) -> None:
    strengths = "".join(f'<span class="tag">{escape(term)}</span>' for term in match.matching_terms) or '<span class="note">No explicit overlap detected</span>'
    gaps = "".join(f'<span class="tag missing">{escape(term)}</span>' for term in match.missing_terms) or '<span class="note">No major gaps detected</span>'
    st.markdown(
        f"""<article class="job-card"><div class="job-top"><div><div class="job-title">{escape(match.job.title)}</div>
        <div class="meta">{escape(match.job.company)} · {escape(match.job.location)}</div></div><div class="score">{match.score}%<br><small>match</small></div></div>
        <div class="salary">{escape(salary_text(match))}</div><div><strong>CV evidence</strong><br>{strengths}</div>
        <div style="margin-top:.55rem"><strong>Missing or unclear</strong><br>{gaps}</div></article>""",
        unsafe_allow_html=True,
    )
    if match.job.url:
        st.link_button("View job ↗", match.job.url)


if find_clicked:
    try:
        if not keywords.strip():
            raise ValueError("Enter a target role or keywords.")
        cv_text = get_cv()
        with st.spinner("Searching and comparing current jobs…"):
            jobs = search_jobs(
                get_credential("ADZUNA_APP_ID"),
                get_credential("ADZUNA_APP_KEY"),
                country_code,
                keywords,
                location,
                result_count,
            )
            matches = rank_jobs(cv_text, jobs)
        st.session_state["matches"] = matches
    except Exception as exc:
        st.error(str(exc))

if manual_clicked:
    try:
        cv_text = get_cv()
        if not manual_title.strip() or not manual_description.strip():
            raise ValueError("Add both the job title and job description.")
        manual_job = Job("manual", manual_title, manual_company or "Company not listed", location or "Location not listed", manual_description, "", source="Manual")
        st.session_state["matches"] = rank_jobs(cv_text, [manual_job])
    except Exception as exc:
        st.error(str(exc))

matches = st.session_state.get("matches", [])
if matches:
    st.divider()
    st.subheader(f"Recommended roles · {len(matches)} matches")
    st.caption("Match scores are explainable keyword/skill coverage—not hiring predictions. Salary estimates are labeled and may differ from actual compensation.")
    for match in matches:
        render_match(match)

import streamlit as st


def set_theme(theme="Dark"):

    if theme == "Dark":

        st.markdown("""
        <style>

        .stApp{
            background: linear-gradient(135deg,#0f172a,#1e293b,#111827);
            color:white;
        }

        .main{
            background: transparent;
        }

        div[data-testid="stMetric"]{
            background:rgba(255,255,255,0.08);
            backdrop-filter:blur(14px);
            border-radius:18px;
            padding:18px;
            border:1px solid rgba(255,255,255,.15);
            box-shadow:0 8px 32px rgba(0,0,0,.35);
        }

        div[data-testid="stVerticalBlock"]{
            border-radius:18px;
        }

        .stButton>button{
            width:100%;
            border-radius:12px;
            border:none;
            color:white;
            background:linear-gradient(90deg,#2563eb,#7c3aed);
            font-weight:bold;
            padding:12px;
            transition:.3s;
        }

        .stButton>button:hover{
            transform:scale(1.03);
            box-shadow:0 0 20px rgba(37,99,235,.6);
        }

        textarea{
            border-radius:15px !important;
            background:rgba(255,255,255,.08)!important;
            color:white!important;
        }

        .stProgress > div > div > div{
            background:#22c55e;
        }

        h1,h2,h3,h4{
            color:white;
        }

        </style>
        """, unsafe_allow_html=True)

    else:

        st.markdown("""
        <style>

        .stApp{
            background:#f4f7fc;
            color:#111827;
        }

        div[data-testid="stMetric"]{
            background:white;
            border-radius:18px;
            padding:18px;
            box-shadow:0 6px 20px rgba(0,0,0,.08);
        }

        .stButton>button{
            width:100%;
            border-radius:12px;
            border:none;
            color:white;
            background:#2563eb;
            font-weight:bold;
            padding:12px;
        }

        .stButton>button:hover{
            background:#1d4ed8;
        }

        textarea{
            border-radius:15px !important;
        }

        .stProgress > div > div > div{
            background:#16a34a;
        }

        </style>
        """, unsafe_allow_html=True)
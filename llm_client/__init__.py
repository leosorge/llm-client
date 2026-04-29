"""
llm_client — Modulo LLM unificato per i repo leosorge.
Supporta Regolo/Apertus-70B (abbonamento) e Google Gemini 2.5 Flash (a consumo).

Installazione da GitHub:
    pip install git+https://github.com/leosorge/llm-client.git

Utilizzo in un'app Streamlit:
    from llm_client import render_provider_selector, generate

    render_provider_selector()          # radio button in sidebar
    testo = generate(prompt="...", system="...")

Secrets richiesti (Streamlit Cloud → Settings → Secrets):
    [regolo]
    REGOLO_API_KEY = "sk-..."

    [gemini]
    GEMINI_API_KEY = "AIza..."
"""

from __future__ import annotations

import os

# ── Rilevamento Streamlit ────────────────────────────────────────────────────
try:
    import streamlit as st
    _HAS_ST = True
except ImportError:
    _HAS_ST = False


# ── Catalogo provider ────────────────────────────────────────────────────────
_PROVIDERS: dict[str, dict] = {
    "🇪🇺 Regolo / Apertus-70B  (abbonamento)": {
        "id":       "regolo",
        "model":    "apertus-70b",
        "base_url": "https://api.regolo.ai/v1",
    },
    "⚡ Google Gemini 2.5 Flash  (a consumo)": {
        "id":    "gemini",
        "model": "gemini-2.5-flash",
    },
}

_DEFAULT_PROVIDER = list(_PROVIDERS.keys())[0]   # Regolo come default


# ── Selezione provider ───────────────────────────────────────────────────────

def render_provider_selector(location: str = "sidebar") -> None:
    """
    Mostra il widget di scelta provider in un'app Streamlit.
    Chiama una volta in cima all'app, prima di qualsiasi generate().

    Args:
        location: "sidebar" (default) oppure "main".
    """
    if not _HAS_ST:
        return

    container = st.sidebar if location == "sidebar" else st

    if "llm_provider" not in st.session_state:
        st.session_state.llm_provider = _DEFAULT_PROVIDER

    st.session_state.llm_provider = container.radio(
        "🤖 Provider LLM",
        options=list(_PROVIDERS.keys()),
        index=list(_PROVIDERS.keys()).index(st.session_state.llm_provider),
        key="_llm_provider_radio",
        help="Regolo: abbonamento mensile — Gemini: pay-per-use",
    )


def _active_provider() -> dict:
    """Restituisce la config del provider attivo."""
    env = os.getenv("LLM_PROVIDER", "").strip().lower()
    if env == "regolo":
        return _PROVIDERS[_DEFAULT_PROVIDER]
    if env == "gemini":
        return list(_PROVIDERS.values())[1]

    if _HAS_ST and "llm_provider" in st.session_state:
        return _PROVIDERS.get(st.session_state.llm_provider, _PROVIDERS[_DEFAULT_PROVIDER])

    return _PROVIDERS[_DEFAULT_PROVIDER]


# ── API unificata ────────────────────────────────────────────────────────────

def generate(
    prompt:      str,
    system:      str   = "",
    max_tokens:  int   = 2048,
    temperature: float = 0.3,
) -> str:
    """
    Genera testo con il provider attivo.

    Args:
        prompt:      messaggio utente (obbligatorio)
        system:      istruzione di sistema (opzionale)
        max_tokens:  limite token output (default 2048)
        temperature: 0 = deterministico, 1 = creativo (default 0.3)

    Returns:
        Stringa con il testo generato.

    Raises:
        RuntimeError: se la chiave API non è configurata.
    """
    provider = _active_provider()
    if provider["id"] == "regolo":
        return _call_regolo(prompt, system, max_tokens, temperature, provider)
    return _call_gemini(prompt, system, max_tokens, temperature, provider)


def active_provider_name() -> str:
    """Restituisce il nome leggibile del provider attivo (per log/debug)."""
    p = _active_provider()
    return f"{p['id'].capitalize()} / {p['model']}"


# ── Implementazioni interne ──────────────────────────────────────────────────

def _get_secret(key: str) -> str:
    if _HAS_ST:
        try:
            return st.secrets[key]
        except (KeyError, AttributeError):
            pass
        section = key.split("_")[0].lower()
        try:
            return st.secrets[section][key]
        except (KeyError, AttributeError):
            pass
    val = os.getenv(key, "")
    if val:
        return val
    raise RuntimeError(
        f"Chiave API '{key}' non trovata. "
        "Aggiungila in Streamlit Secrets oppure come variabile d'ambiente."
    )


def _call_regolo(prompt, system, max_tokens, temperature, provider) -> str:
    from openai import OpenAI

    client = OpenAI(
        api_key=_get_secret("REGOLO_API_KEY"),
        base_url=provider["base_url"],
    )
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = client.chat.completions.create(
        model=provider["model"],
        messages=messages,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return resp.choices[0].message.content.strip()


def _call_gemini(prompt, system, max_tokens, temperature, provider) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=_get_secret("GEMINI_API_KEY"))
    full_prompt = f"{system}\n\n{prompt}" if system else prompt

    resp = client.models.generate_content(
        model=provider["model"],
        contents=full_prompt,
        config=types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        ),
    )
    return resp.text.strip()

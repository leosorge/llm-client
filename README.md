# llm-client

Modulo LLM unificato per tutti i repo `leosorge`.  
Supporta **Regolo / Apertus-70B** (abbonamento) e **Google Gemini 2.5 Flash** (a consumo) con un'unica interfaccia.

## Installazione

```bash
pip install git+https://github.com/leosorge/llm-client.git
```

In `requirements.txt`:
```
git+https://github.com/leosorge/llm-client.git
```

## Utilizzo in un'app Streamlit

```python
from llm_client import render_provider_selector, generate

# In cima all'app — mostra il radio button in sidebar per scegliere il provider
render_provider_selector()

# Genera testo con il provider selezionato
risposta = generate(
    prompt="Analizza questo testo: ...",
    system="Sei un assistente esperto.",
)
```

## Utilizzo senza Streamlit

```python
import os
os.environ["LLM_PROVIDER"] = "gemini"   # oppure "regolo"
os.environ["GEMINI_API_KEY"] = "AIza..."

from llm_client import generate
risposta = generate(prompt="Ciao!")
```

## Secrets (Streamlit Cloud)

In **Settings → Secrets**:

```toml
[regolo]
REGOLO_API_KEY = "sk-..."

[gemini]
GEMINI_API_KEY = "AIza..."
```

## API

### `render_provider_selector(location="sidebar")`
Mostra il widget radio per scegliere il provider. Chiamare una volta all'avvio dell'app.  
`location`: `"sidebar"` (default) oppure `"main"`.

### `generate(prompt, system="", max_tokens=2048, temperature=0.3) → str`
Genera testo con il provider attivo.

### `active_provider_name() → str`
Restituisce il nome del provider attivo (utile per log/debug).

## Provider

| Provider | Modello | Costo |
|---|---|---|
| Regolo | `apertus-70b` | Incluso nell'abbonamento Core (€39/mese) |
| Google | `gemini-2.5-flash` | Pay-per-use |

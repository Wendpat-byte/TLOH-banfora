# Copilot Instructions for this project

Purpose
- Help AI agents quickly become productive on this single-file Streamlit app that manages TLOH data.

Big picture
- This is a Streamlit monolith implemented primarily in `TLOH_3.py`.
- UI pages are implemented as functions: `page_connexion`, `page_accueil`, `page_nouvel_enregistrement`, etc.
- Data persistence is MySQL accessed via `mysql.connector` through helper functions `obtenir_connexion_db()` and `executer_requete()`.
- App flow uses `st.session_state` keys (notably `page_actuelle`, `authentifie`, `info_generales`, `maladies_endemiques`, `maladies_tropicales`) to drive multi-page behavior.

Key files to inspect
- `TLOH_3.py` — single source of truth for UI, DB access, configuration and business logic.

How to run locally
- Install dependencies (at minimum): `streamlit`, `pandas`, `mysql-connector-python`.
- Run the app: 

```bash
pip install streamlit pandas mysql-connector-python
streamlit run "TLOH_3.py"
```

Database and environment notes
- Database connection is configured in `Configuration.CONFIG_DB` inside `TLOH_3.py`. Default values are hard-coded (host: `localhost`, user: `root`, password: `1234`, database: `mydb`).
- Action for agents: never commit secrets. Prefer adding environment-variable support or instructing developers to update `Configuration.CONFIG_DB` before running.
- All SQL runs through `executer_requete()` which opens a connection via the `obtenir_connexion_db()` context manager. Queries are parameterized — prefer this pattern for new DB code.

Project-specific conventions & patterns
- French UI text and comments — preserve French wording in UI strings unless the user requests translation.
- Single-file structure: add small refactors (helpers/modules) only when necessary; maintain existing function-based page separation.
- Session-state keys are authoritative for navigation; mutate them to change pages and call `st.rerun()` to refresh.
- Error handling mixes `logger` + `st.error()` — preserve both logging and user-facing errors.

Common edit patterns for agents
- To add a new page: create a new `page_<name>()` function and set/observe `st.session_state['page_actuelle']` in the main navigation.
- To query DB: use `executer_requete(query, params, fetch=True)` and expect a list of dictionaries when `fetch=True`.
- To update DB config: edit `Configuration.CONFIG_DB` or add env-var resolution before modifying defaults.

Integration points
- MySQL (local or remote)
- Streamlit session state and rendering
- Logging via Python `logging` module (logger = `logging.getLogger(__name__)`)

Quality & safety notes for AI-generated code
- Keep SQL parameterized. Do not format SQL strings with user input directly.
- Preserve French UI/variable names unless asked to internationalize.
- Avoid committing credentials. Recommend adding instructions or code to load DB config from environment variables.

Small gotchas discovered in `TLOH_3.py`
- Occasional typos (e.g., `avec colonne3` appears instead of `with colonne3`) — search file for `avec ` to find similar accidental tokens.
- Large single-file complexity: prefer minimal, localized refactors.

If anything here is unclear or you want a different scope (split app into modules, add env var handling, or create a requirements file), tell me which direction and I will update this file accordingly.
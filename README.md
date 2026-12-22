# MagBIO LCA Hub (EFB) - application code

Streamlit app for the life cycle sustainability work of MagBIO Work Package 4 (Horizon Europe MSCA, grant 101299576), hosted by Europe for Business (EFB).

This public repository holds **code only**. The project's confidential data and the sign-in settings are kept privately on the server (Streamlit Secrets) and are never committed. The files in `data/` are **samples** for development and tests, except the illustrative process model and placeholder factors.

- Whole app behind personal sign-in (salted SHA-256 hashes only; no codes in the repo).
- Trust layer: every fact shows its source and how far it is verified.
- 3D schematic of the proposed functional unit and a looping system-boundary animation.
- Matrix engine h = C·B·A⁻¹·f; placeholder inputs make results non-reportable.
- Partner data entry is locked until a persistent database is connected.

Run locally: `pip install -r requirements.txt pytest && pytest -q && streamlit run app/streamlit_app.py`

# Streamlit Page Notes

The Streamlit app currently uses a single `app.py` controller with sidebar navigation.

This structure is intentional for portfolio deployment:

- One entry point is easier to deploy on Streamlit Community Cloud.
- Sidebar navigation keeps all analysis sections in one app session.
- The `pages/` folder is reserved for future migration to native Streamlit multipage files if needed.

Current logical pages inside `app.py`:

- Executive Overview
- Music Trends
- Artist Intelligence
- Genre Intelligence
- Listener Analytics
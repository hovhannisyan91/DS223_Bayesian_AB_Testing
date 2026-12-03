# Streamlit frontend

From the repository root, install `requirements-dev.txt`, start the API, and run:

```bash
streamlit run app/front/main.py
```

`API_URL` defaults to `http://localhost:8000`; Compose sets it to
`http://backend:8000`. The frontend requires the API and reports connection
errors in the page.

Create a three-offer example to see one click update Beta priors. PostgreSQL
stores projects and observations; Streamlit stores only the current display
and loaded views. See [the product guide](../../docs/examples.md).

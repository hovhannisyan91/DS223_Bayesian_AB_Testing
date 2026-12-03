# Five-minute product demo

1. Start the stack with `docker compose up --build -d` from `app/`.
   Check `docker compose ps -a`: ETL exits 0; database and API are healthy.
2. Open <http://localhost:8501>, choose **Create three-offer example**, and
   explain that three alternatives compete for two slots.
3. Open **Interaction**. Click Alternative 1 in the first display.
4. Open **Analytics**. Show means 2/3, 1/3, and 1/2. Explain the prior,
   observed CTR, and why an unobserved offer is still uncertain.
5. Open a fresh browser session. The saved project and feedback still exist.
6. Try **Resample without update**. Counters stay unchanged. Complete a
   **No click / Next round** to add impressions and failures.
7. Open <http://localhost:8000/docs> and inspect the same project through GET.
8. Reset the selected demo project: settings stay, observations clear.
   Delete it and verify it disappears.

Use [the worked example](examples.md) for exact numbers and runnable requests.
Reference details come from the Python docstrings on the API, Models, APP and
ETL pages. The Quarto tutorial teaches how to build the components in stages.

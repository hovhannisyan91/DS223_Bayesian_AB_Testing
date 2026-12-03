# Standalone arithmetic example

Run `python -m app.ds.main` from the repository root to see the three-offer
posterior means without starting any services. The function's docstring includes
examples executed by pytest. This folder is not a deployed service.

In the working product, Thompson sampling and plotting run in
`app/front/bandit_utils.py`. Validated posterior updates run in
`app/backend/db/crud.py` as part of the feedback transaction.

See [the three-offer example](../../docs/examples.md) for the update rules and
[the tutorial](../../tutorial/index.qmd) for the development lessons.

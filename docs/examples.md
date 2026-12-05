# A three-offer example

Imagine three offers: a discount, free delivery and a gift. There is room to
show two. Each starts with a **Beta(1, 1)** prior: its posterior mean is
`1 / (1 + 1) = 0.5`. This prior expresses uncertainty; it is not an observed CTR.

## Try it in the application

1. On **Create Carousels**, click **Create three-offer example**.
2. Open **Interaction**. The first display is alternatives 1 and 2.
3. Click **Alternative 1** once.
4. Open **Analytics** and inspect the detailed table.

After that first completed round:

| Alternative | Impressions | Clicks | Alpha | Beta | Posterior mean | Empirical CTR |
|---|---:|---:|---:|---:|---:|---:|
| 1: clicked | 1 | 1 | 2 | 1 | 2/3 | 100% |
| 2: shown without a click | 1 | 0 | 1 | 2 | 1/3 | 0% |
| 3: hidden | 0 | 0 | 1 | 1 | 1/2 | 0% (no observations) |

A completed round adds an impression to each displayed option. A click adds one
to alpha; being displayed without a click adds one to beta. Hidden offers do
not change. This model treats every displayed, unclicked option as a failure.

The next display uses **Thompson sampling**: draw one value from each option's
Beta distribution and show the two largest draws. The current leader will not
necessarily appear every time. Resampling does not record another observation.

## Try it through the API

Use the playground at <http://localhost:8000/docs>. Create a project:

```json
{"name": "Three offers", "total_alternatives": 3, "visible_count": 2}
```

Copy the returned full UUID from `id`. Send this body to
`POST /interactions`, replacing the placeholder:

```json
{
  "carousel_id": "YOUR_FULL_UUID",
  "round": 1,
  "displayed": [1, 2],
  "clicked": 1,
  "reward": 1
}
```

Read it back with `GET /carousels/{carousel_id}`. Expect the table above and
`round_number: 2`. Alternative `alt_id` values are scoped to the carousel;
the separate database `id` field is not used for clicks.

For round 2, submit the same display with `clicked: null`, `reward: 0`, and
`round: 2`. There are now 1 click, 4 offer impressions and 2 completed rounds:

- **Average reward:** 1 / 2 = 50% of rounds received a click.
- **Empirical CTR:** 1 / 4 = 25% of displayed offers received a click.

Repeating round 1 returns **409** and leaves the saved state unchanged. Clicking
an option outside the submitted display, repeating a display ID, or sending a
contradictory reward returns **422**.

## Run the checked Python example

With the API running and the development dependencies installed, run from the
repository root:

```bash
uv run python examples/carousel_walkthrough.py
```

Expected output:

```text
After clicking offer 1 (offers 1 and 2 displayed):
Offer 1: alpha=2, beta=1, mean=0.667
Offer 2: alpha=1, beta=2, mean=0.333
Offer 3: alpha=1, beta=1, mean=0.500
After a no-click round: clicks=1, impressions=4, rounds=2
Average reward=50%; empirical CTR=25%
Temporary example deleted.
```

The script creates and cleans up its own project. Set `API_URL` if your API uses
a different host or port.

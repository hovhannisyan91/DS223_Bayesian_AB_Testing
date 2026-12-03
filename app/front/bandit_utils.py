"""Frontend state, Thompson sampling and analytics helpers.

PostgreSQL, accessed through FastAPI, owns settings, counters and history.
Streamlit keeps a view of that data plus the currently sampled display. Loading
a new browser session retrieves saved projects; it samples a new display.

For Beta(alpha, beta), posterior mean = alpha / (alpha + beta). With a uniform
Beta(1, 1) prior, one click gives Beta(2, 1), whose mean is 2/3.
"""

import random
from typing import Optional

import numpy as np
import pandas as pd
import streamlit as st
from scipy.stats import beta as scipy_beta

import api_client

DEFAULT_ALPHA = 1
DEFAULT_BETA = 1
ALTERNATIVE_COLUMNS = ["alt_id", "title", "alpha", "beta", "impressions", "clicks"]


def _api(method: str, path: str, **kwargs):
    """Translate backend errors into an actionable Streamlit message."""
    try:
        return api_client.request(method, path, **kwargs)
    except api_client.APIError as exc:
        st.error(str(exc))
        st.stop()


def _store_carousel(record: dict) -> str:
    """Convert API JSON to the frontend view, preserving an unchanged display."""
    cid = record["id"]
    previous = st.session_state.carousels.get(cid, {})
    display = previous.get("current_display_ids", []) if previous.get("round_number") == record["round_number"] else []
    st.session_state.carousels[cid] = {
        "carousel_id": cid,
        "name": record["name"],
        "total_alternatives": record["total_alternatives"],
        "visible_count": record["visible_count"],
        "created_at": record["created_at"],
        "round_number": record["round_number"],
        "alternatives": pd.DataFrame(record["alternatives"])[ALTERNATIVE_COLUMNS],
        "history": record["interactions"],
        "current_display_ids": display,
    }
    return cid


def init_state() -> None:
    """Load saved projects on each rerun and initialize the active selection.

    If another session has completed a round, its fresh counters are loaded and
    the old display is discarded. Unavailable APIs produce a visible error.
    """
    if "carousels" not in st.session_state:
        st.session_state.carousels = {}
    if "active_carousel_id" not in st.session_state:
        st.session_state.active_carousel_id = None
    records = _api("GET", "/carousels")
    live_ids = {_store_carousel(record) for record in records}
    for cid in list(st.session_state.carousels):
        if cid not in live_ids:
            del st.session_state.carousels[cid]
    if st.session_state.active_carousel_id not in live_ids:
        st.session_state.active_carousel_id = None


def create_alternatives_df(total_alternatives: int) -> pd.DataFrame:
    """Build a teaching table with IDs 1..N, uniform priors and zero counters.

    Args:
        total_alternatives: Number of options; must be positive.

    Returns:
        DataFrame with IDs, titles, alpha, beta, impressions and clicks.

    Raises:
        ValueError: The requested number of alternatives is not positive.
    """
    if total_alternatives < 1:
        raise ValueError("At least one alternative is required")
    return pd.DataFrame([
        {"alt_id": i, "title": f"Alternative {i}", "alpha": DEFAULT_ALPHA, "beta": DEFAULT_BETA, "impressions": 0, "clicks": 0}
        for i in range(1, total_alternatives + 1)
    ])


def create_carousel(name: str, total_alternatives: int, visible_count: int) -> str:
    """Persist a new project through FastAPI and return its full UUID string."""
    record = _api("POST", "/carousels", json={
        "name": name, "total_alternatives": total_alternatives, "visible_count": visible_count,
    })
    cid = _store_carousel(record)
    st.session_state.active_carousel_id = cid
    return cid


def create_example_carousel() -> str:
    """Create three offers and initially show [1, 2] for the worked example.

    Clicking option 1 once gives posteriors (2, 1), (1, 2), (1, 1).
    Subsequent displays use Thompson sampling as in any other carousel.
    """
    cid = create_carousel("Example: three offers", 3, 2)
    st.session_state.carousels[cid]["current_display_ids"] = [1, 2]
    return cid


def get_carousel(carousel_id: str) -> dict:
    """Return the loaded project view; raise KeyError if it is unavailable."""
    return st.session_state.carousels[carousel_id]


def get_carousel_options() -> dict[str, str]:
    """Map saved UUIDs to readable labels for the project selector."""
    return {cid: f"{data['name']} ({data['visible_count']}/{data['total_alternatives']})"
            for cid, data in st.session_state.carousels.items()}


def get_stats_df(carousel_id: str) -> pd.DataFrame:
    """Return a copy with posterior mean and observed click-through rate.

    Unobserved options have empirical CTR 0 and posterior mean 0.5. CTR counts
    clicks per displayed option, so it differs from click reward per round.
    """
    df = get_carousel(carousel_id)["alternatives"].copy()
    df["posterior_mean"] = df["alpha"] / (df["alpha"] + df["beta"])
    df["empirical_ctr"] = df["clicks"] / df["impressions"].replace(0, np.nan)
    df["empirical_ctr"] = df["empirical_ctr"].fillna(0.0)
    return df


def get_champion_alt_id(carousel_id: str) -> Optional[int]:
    """Choose the highest posterior mean, breaking ties by clicks, views, ID.

    This is a descriptive leader, not a claim of statistical significance.
    Thompson sampling can still explore other options.
    """
    stats = get_stats_df(carousel_id).sort_values(
        ["posterior_mean", "clicks", "impressions", "alt_id"],
        ascending=[False, False, False, True],
    )
    return None if stats.empty else int(stats.iloc[0]["alt_id"])


def beta_pdf_points(alpha: int, beta: int, num_points: int = 200) -> pd.DataFrame:
    """Return theta and Beta density samples for a posterior plot.

    Args:
        alpha: Positive success parameter.
        beta: Positive failure parameter.
        num_points: Number of interior probability values, at least two.

    Returns:
        A table with theta between 0.001 and 0.999 and its probability density.

    Raises:
        ValueError: A parameter is nonpositive or fewer than two points requested.
    """
    if alpha <= 0 or beta <= 0 or num_points < 2:
        raise ValueError("Alpha and beta must be positive; num_points must be at least 2")
    x = np.linspace(0.001, 0.999, num_points)
    return pd.DataFrame({"theta": x, "density": scipy_beta.pdf(x, alpha, beta)})


def sample_carousel(carousel_id: str) -> None:
    """Draw one Beta sample per option and show the highest-scoring K options.

    Sampling does not count as an impression. Counters change only when a user
    completes a round by clicking an option or choosing No click / Next round.
    """
    carousel = get_carousel(carousel_id)
    samples = [(int(row["alt_id"]), random.betavariate(int(row["alpha"]), int(row["beta"])))
               for _, row in get_stats_df(carousel_id).iterrows()]
    samples.sort(key=lambda pair: pair[1], reverse=True)
    carousel["current_display_ids"] = [alt_id for alt_id, _ in samples[:carousel["visible_count"]]]


def get_current_display_df(carousel_id: str) -> pd.DataFrame:
    """Return visible options in slot order, sampling if no display exists."""
    carousel = get_carousel(carousel_id)
    if not carousel["current_display_ids"]:
        sample_carousel(carousel_id)
    ids = carousel["current_display_ids"]
    stats = get_stats_df(carousel_id)
    view = stats[stats["alt_id"].isin(ids)].copy()
    view["slot"] = view["alt_id"].apply(lambda alt_id: ids.index(alt_id) + 1)
    return view.sort_values("slot").reset_index(drop=True)


def update_after_feedback(carousel_id: str, clicked_alt_id: Optional[int] = None) -> None:
    """Submit one round, reload committed counters and sample the next display.

    Args:
        carousel_id: Full UUID of the loaded project.
        clicked_alt_id: Displayed option ID, or None for no click.

    Notes:
        The API validates the current round and saves history and counters in
        one transaction. A stale client receives 409 and must reload.
    """
    carousel = get_carousel(carousel_id)
    if not carousel["current_display_ids"]:
        sample_carousel(carousel_id)
    _api("POST", "/interactions", json={
        "carousel_id": carousel_id,
        "round": carousel["round_number"],
        "displayed": carousel["current_display_ids"],
        "clicked": clicked_alt_id,
        "reward": int(clicked_alt_id is not None),
    })
    _store_carousel(_api("GET", f"/carousels/{carousel_id}"))
    sample_carousel(carousel_id)


def reset_carousel(carousel_id: str) -> None:
    """Reset persisted statistics/history and sample a fresh display."""
    _store_carousel(_api("PUT", f"/carousels/{carousel_id}/reset"))
    sample_carousel(carousel_id)


def delete_carousel(carousel_id: str) -> None:
    """Delete the saved project before removing it from the local view."""
    _api("DELETE", f"/carousels/{carousel_id}")
    st.session_state.carousels.pop(carousel_id, None)
    if st.session_state.active_carousel_id == carousel_id:
        st.session_state.active_carousel_id = None


def carousels_table() -> pd.DataFrame:
    """Summarize projects; click reward is clicks per completed round."""
    rows = []
    for cid, carousel in st.session_state.carousels.items():
        stats = get_stats_df(cid)
        impressions = int(stats["impressions"].sum())
        clicks = int(stats["clicks"].sum())
        rounds = len(carousel["history"])
        rows.append({
            "carousel_id": cid, "name": carousel["name"],
            "visible_count": carousel["visible_count"],
            "total_alternatives": carousel["total_alternatives"],
            "created_at": carousel["created_at"], "round_number": carousel["round_number"],
            "total_impressions": impressions, "total_clicks": clicks,
            "average_reward": f"{clicks / rounds if rounds else 0.0:.2%}",
        })
    return pd.DataFrame(rows)


def select_carousel_widget(key_suffix: str = "") -> Optional[str]:
    """Render a project selector and remember the chosen UUID for other pages."""
    options = get_carousel_options()
    if not options:
        st.info("Create a carousel first on the Create Carousels page.")
        return None
    ids = list(options)
    active = st.session_state.active_carousel_id
    if active not in ids:
        active = ids[0]
    widget_key = f"carousel_select_{key_suffix}"
    # Explicitly sync selectors after creation or navigation. An index alone
    # does not replace a previous widget value when a new project is created.
    if st.session_state.get(widget_key) != active:
        st.session_state[widget_key] = active

    def remember_selection():
        st.session_state.active_carousel_id = st.session_state[widget_key]

    selected_id = st.selectbox(
        "Choose carousel", ids, index=None,
        format_func=lambda cid: options[cid], key=widget_key,
        on_change=remember_selection,
    )
    st.session_state.active_carousel_id = selected_id
    return selected_id

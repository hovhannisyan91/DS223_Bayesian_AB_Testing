"""A standalone arithmetic example; this is not a deployed service.

Run "python -m app.ds.main" from the repository root to see the posterior
means after displaying alternatives 1 and 2 and clicking alternative 1.
"""

def posterior_mean(alpha: int, beta: int) -> float:
    """Calculate the mean of a Beta distribution.

    Args:
        alpha: Positive prior-plus-success count.
        beta: Positive prior-plus-failure count.

    Returns:
        Estimated probability, alpha / (alpha + beta).

    Raises:
        ValueError: Either count is nonpositive.

    Examples:
        >>> posterior_mean(1, 1)
        0.5
        >>> round(posterior_mean(2, 1), 3)
        0.667
        >>> round(posterior_mean(1, 2), 3)
        0.333
    """
    if alpha <= 0 or beta <= 0:
        raise ValueError("Alpha and beta must be positive")
    return alpha / (alpha + beta)


def main() -> None:
    """Print a clicked, an unclicked and a hidden offer's posterior means."""
    for offer_id, (alpha, beta) in enumerate([(2, 1), (1, 2), (1, 1)], start=1):
        print(f"Offer {offer_id}: {posterior_mean(alpha, beta):.3f}")


if __name__ == "__main__":
    main()

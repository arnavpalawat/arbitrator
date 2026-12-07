"""Event matching engine — matches the same event across platforms."""

from __future__ import annotations

import logging
from collections import defaultdict

from rapidfuzz import fuzz

from arbitrator.config import settings
from arbitrator.matching.manual_mappings import MANUAL_MAPPINGS
from arbitrator.matching.normalizer import normalize_title
from arbitrator.models.event import NormalizedEvent, NormalizedMarket, Platform

logger = logging.getLogger(__name__)


def match_markets(
    markets_by_platform: dict[Platform, list[NormalizedMarket]],
    threshold: float | None = None,
) -> list[NormalizedEvent]:
    """Match markets across platforms into unified events.

    Uses a three-tier approach:
    1. Manual mappings (highest confidence)
    2. Fuzzy title matching
    """
    if threshold is None:
        threshold = settings.match_threshold

    events: list[NormalizedEvent] = []

    # Tier 1: Manual mappings
    events.extend(_apply_manual_mappings(markets_by_platform))

    # Collect unmatched markets
    matched_ids: set[tuple[Platform, str]] = set()
    for event in events:
        for m in event.markets:
            matched_ids.add((m.platform, m.platform_id))

    unmatched: list[NormalizedMarket] = []
    for platform, markets in markets_by_platform.items():
        for m in markets:
            if (platform, m.platform_id) not in matched_ids:
                unmatched.append(m)

    # Tier 2: Fuzzy matching
    events.extend(_fuzzy_match(unmatched, threshold))

    return events


def _apply_manual_mappings(
    markets_by_platform: dict[Platform, list[NormalizedMarket]],
) -> list[NormalizedEvent]:
    """Match markets using the curated manual mapping table."""
    events: list[NormalizedEvent] = []

    # Build lookup: (platform, platform_id) -> market
    lookup: dict[tuple[Platform, str], NormalizedMarket] = {}
    for platform, markets in markets_by_platform.items():
        for m in markets:
            lookup[(platform, m.platform_id)] = m

    for canonical_name, platform_ids in MANUAL_MAPPINGS.items():
        matched_markets: list[NormalizedMarket] = []
        for platform, pid in platform_ids.items():
            if (platform, pid) in lookup:
                matched_markets.append(lookup[(platform, pid)])
        if len(matched_markets) >= 2:
            events.append(
                NormalizedEvent(
                    title=canonical_name,
                    markets=matched_markets,
                    match_confidence=1.0,
                )
            )

    return events


def _fuzzy_match(
    markets: list[NormalizedMarket],
    threshold: float,
) -> list[NormalizedEvent]:
    """Match markets by fuzzy title similarity."""
    if not markets:
        return []

    # Group by normalized title for quick exact matches first
    by_normalized: dict[str, list[NormalizedMarket]] = defaultdict(list)
    for m in markets:
        by_normalized[normalize_title(m.title)].append(m)

    # Merge exact normalized matches that span multiple platforms
    events: list[NormalizedEvent] = []
    used_indices: set[int] = set()
    market_list = list(markets)

    # Exact normalized matches
    for group in by_normalized.values():
        platforms = {m.platform for m in group}
        if len(platforms) >= 2:
            events.append(
                NormalizedEvent(
                    title=group[0].title,
                    markets=group,
                    match_confidence=1.0,
                )
            )
            for m in group:
                idx = market_list.index(m)
                used_indices.add(idx)

    # Fuzzy matching on remaining
    remaining = [(i, m) for i, m in enumerate(market_list) if i not in used_indices]

    for i, (idx_a, market_a) in enumerate(remaining):
        if idx_a in used_indices:
            continue
        norm_a = normalize_title(market_a.title)
        cluster = [market_a]
        best_score = 0.0

        for idx_b, market_b in remaining[i + 1 :]:
            if idx_b in used_indices:
                continue
            if market_b.platform == market_a.platform:
                continue

            norm_b = normalize_title(market_b.title)
            score = fuzz.token_sort_ratio(norm_a, norm_b) / 100.0

            if score >= threshold:
                cluster.append(market_b)
                used_indices.add(idx_b)
                best_score = max(best_score, score)

        if len(cluster) >= 2:
            used_indices.add(idx_a)
            events.append(
                NormalizedEvent(
                    title=market_a.title,
                    markets=cluster,
                    match_confidence=best_score,
                )
            )

    return events

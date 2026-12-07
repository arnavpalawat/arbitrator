# Arbitrator — Prediction Market Arbitrage Edge Finder

## Project Goal

Build an **arbitrage edge finder for prediction markets**. The tool should identify mispriced contracts and arbitrage opportunities across prediction market platforms (e.g., Polymarket, Kalshi, PredictIt, Manifold).

## Core Requirements

- **Cross-platform price aggregation**: Fetch and normalize odds/prices from multiple prediction market APIs.
- **Arbitrage detection**: Identify opportunities where the combined cost of covering all outcomes is less than 1 (guaranteed profit) or where the same event is priced differently across platforms.
- **Edge scoring**: Rank opportunities by expected value, liquidity, and time sensitivity.
- **Real-time monitoring**: Continuously scan for new opportunities as prices update.
- **Alerting**: Notify when actionable arbitrage edges appear.

## Key Concepts

- **Arbitrage**: Buying complementary positions across markets such that you profit regardless of outcome.
- **Edge**: A pricing inefficiency where expected value is positive.
- **Implied probability**: Converting market prices to probabilities (e.g., a contract at $0.60 implies 60% probability).
- **Overround/vig**: The total implied probability across all outcomes in a market; values < 1.0 across platforms signal arbitrage.

## Architecture Guidelines

- Keep platform integrations modular — one adapter per market source.
- Separate data fetching, normalization, arbitrage logic, and presentation layers.
- Prefer TypeScript or Python (confirm with user if not yet decided).
- Write tests for arbitrage math and edge detection logic.
- Handle rate limits and API failures gracefully.

## Branch Context

We are on the `arb-finder` branch. All work on this branch is toward building the arbitrage edge finder.

import os

ODDS_API_KEY = os.environ.get("ODDS_API_KEY", "")
ODDS_API_BASE = "https://api.the-odds-api.com/v4"

# Default settings
DEFAULT_SPORT = "americanfootball_nfl"
DEFAULT_REGIONS = "us,us2"  # US-licensed sportsbooks
DEFAULT_MARKETS = "h2h,spreads"  # moneyline and spreads
DEFAULT_ODDS_FORMAT = "american"

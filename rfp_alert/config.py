import os

NAICS_CODES = ["541511", "541512", "541519", "541715", "518210", "541690", "541990"]

# SAM.gov notice type strings; also accept the single-letter codes SAM sometimes returns.
NOTICE_TYPES = {
    "Sources Sought",
    "Special Notice",
    "Presolicitation",
    "Solicitation",
    "Combined Synopsis/Solicitation",
}
NOTICE_TYPE_CODES = {
    "r": "Sources Sought",
    "p": "Presolicitation",
    "o": "Solicitation",
    "k": "Combined Synopsis/Solicitation",
    "s": "Special Notice",
}

SAM_API_KEY = os.environ.get("SAM_API_KEY")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
SLACK_BOT_TOKEN = os.environ.get("SLACK_BOT_TOKEN")
SLACK_CHANNEL_ID = os.environ.get("SLACK_CHANNEL_ID")

ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")

URGENT_BUSINESS_DAYS = 5
LOOKBACK_HOURS = 48
STATE_PATH = "state/seen.json"
AGENCY_OWNERS_PATH = "config/agency_owners.yaml"

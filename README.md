# US PubSec RFI/RFP Alert System

Daily pipeline that pulls new federal opportunities from SAM.gov, filters to
Anthropic-relevant NAICS codes and notice types, enriches each with a Claude
relevance score + suggested response, flags urgent deadlines (holiday-aware),
routes to an account owner, and posts a Slack digest plus targeted DMs.

## Architecture

```
┌──────────┐   ┌────────┐   ┌────────┐   ┌────────────────┐   ┌───────┐
│ SAM.gov  │──▶│ dedup  │──▶│ enrich │──▶│ urgency+routing│──▶│ slack │
│ (source) │   │ (json) │   │(Claude)│   │                │   │digest │
└──────────┘   └────────┘   └────────┘   └────────────────┘   └───┬───┘
     ▲                                                            │
     └── sources/base.py Protocol — add eBuy, DIBBS, forecasts    └─▶ owner DMs
```

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in
```

**SAM.gov API key**: sign up at <https://api.data.gov/signup/>; docs at
<https://open.gsa.gov/api/get-opportunities-public-api/>.

### Environment variables

| Var                 | Purpose                                            |
|---------------------|----------------------------------------------------|
| `SAM_API_KEY`       | SAM.gov Opportunities API key                      |
| `ANTHROPIC_API_KEY` | Claude API key for enrichment                      |
| `SLACK_BOT_TOKEN`   | Slack bot token (`chat:write`)                     |
| `SLACK_CHANNEL_ID`  | Channel for the daily digest                       |
| `ANTHROPIC_MODEL`   | Optional; default `claude-sonnet-4-5`              |

## Running

```bash
python -m rfp_alert --dry-run              # print digest to stdout, no side effects
python -m rfp_alert --dry-run --limit 3    # smoke test
python -m rfp_alert                        # post to Slack + persist state
```

State (seen IDs + content hashes) is written to `state/seen.json`.

## Extending

- **New sources**: implement `sources/base.Source` (`name` + `fetch_new(since)`)
  and add to the pipeline in `run.py`. eBuy, DIBBS, and agency forecast pages
  are the obvious next connectors.
- **Salesforce owner routing**: swap `routing.lookup_owner` for
  `routing.salesforce_lookup` once SFDC creds are wired (see the stub + TODO).

## Scheduling

Run once daily via cron / GitHub Actions / a k8s CronJob:

```cron
0 13 * * 1-5  cd /app && python -m rfp_alert
```

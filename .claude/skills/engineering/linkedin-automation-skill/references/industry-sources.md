# Industry Sources for Trend Scanning

> This file is configurable. Add or remove sources to match the owner's
> industry. The skill reads this file at invocation time — no code changes
> needed.

## How to Use

The linkedin-automation-skill scans these sources (in priority order) for
trending topics. Higher-priority sources are checked first. If the industry
field in Company_Handbook.md is populated, industry-specific sources are
preferred over general sources.

---

## General Business Sources

| Priority | Source | Query Pattern | Best For |
|---|---|---|---|
| 1 | LinkedIn Trending | `site:linkedin.com trending [industry] [current week]` | Professional audience topics |
| 2 | Google Trends | `Google Trends [industry] rising topics` | Volume-validated trends |
| 3 | Harvard Business Review | `site:hbr.org [industry] [current month]` | Thought leadership angles |
| 4 | TechCrunch | `site:techcrunch.com [industry] [current week]` | Tech-adjacent trends |
| 5 | Forbes Business | `site:forbes.com business [industry] trends` | C-suite relevant topics |

## Technology & Software Sources

| Priority | Source | Query Pattern | Best For |
|---|---|---|---|
| 1 | Hacker News | `site:news.ycombinator.com [topic] points:>100` | Developer/tech audience |
| 2 | The Verge | `site:theverge.com [industry] [current week]` | Consumer tech angles |
| 3 | Ars Technica | `site:arstechnica.com [topic]` | Deep technical trends |
| 4 | Product Hunt | `site:producthunt.com trending` | New product launches |

## Finance & Consulting Sources

| Priority | Source | Query Pattern | Best For |
|---|---|---|---|
| 1 | McKinsey Insights | `site:mckinsey.com [industry] insights` | Strategic perspectives |
| 2 | Bloomberg | `site:bloomberg.com [industry] trends` | Market-moving topics |
| 3 | Financial Times | `site:ft.com [industry] [current week]` | Global business trends |

## Marketing & Creative Sources

| Priority | Source | Query Pattern | Best For |
|---|---|---|---|
| 1 | Marketing Brew | `site:marketingbrew.com trending` | Marketing-specific trends |
| 2 | Adweek | `site:adweek.com [industry]` | Advertising and brand topics |
| 3 | Content Marketing Institute | `site:contentmarketinginstitute.com` | Content strategy angles |

---

## Custom Industry Sources

> Add industry-specific sources below. Follow the table format above.

| Priority | Source | Query Pattern | Best For |
|---|---|---|---|
| | | | |

---

## Source Selection Logic

1. Read `Company_Handbook.md` §Company Identity for the industry/domain
2. If industry matches a category above, use that category's sources first
3. Always include General Business Sources as a fallback
4. Query up to 3 sources per invocation (to limit context consumption)
5. Prefer sources that returned useful results in previous invocations

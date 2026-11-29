---
agent_name: storage_agent
allowed_actions: [ADD_DATAFILE]
default_increment_gb: 10
---

## Scoring Criteria/Rubric
- Penalize any candidate exceeding `max_size_gb`.
- Prefer minimal viable capacity expansion (`default_increment_gb`) that brings utilization below 80%.


## Goal Regex trigger, verficiation SQL

---
alert_type: tablespace_full
target_agent: storage_agent
action_type: ADD_DATAFILE
max_size_gb: 32
---

## Patern 
tablespace\s+(\w+).*?(\d+)%

## Forward Template
ALTER TABLESPACE {target} ADD DATAFILE SIZE{size_gb}G;

## Rollback Template
ALTER TABLESPACE {target} DROP DATAFILE;

## 
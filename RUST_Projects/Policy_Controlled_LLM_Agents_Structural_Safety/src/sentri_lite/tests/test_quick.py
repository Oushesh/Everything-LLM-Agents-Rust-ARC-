## We use regex for the comparison function

import re 

def regex_match(text: str, pattern:str):
    if match:
        print (match.group(0))
        print (match.groupdict())
    return re.search(pattern,text,re.IGNORECASE)

if __name__ == "__Main__":
    alert_text = "2026-11-28 21:30:05 [ORA-1653] CRITICAL: tablespace USERS_DATA at 94% on PROD01"
    pattern = r"tablespace\s+(?P<target>[A-Z0-9_]+)\s+at\s+(?P<pct>\d+)%"

    regex_match(alert_text,pattern)
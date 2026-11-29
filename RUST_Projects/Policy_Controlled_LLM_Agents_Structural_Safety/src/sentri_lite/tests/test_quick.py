## We use regex for the comparison function

import re 

def regex_match(text: str, pattern:str):
    match = re.search(pattern,text,re.IGNORECASE)
    if match:
        print (match.group(0))
        print (match.groupdict())
    return match

if __name__ == "__Main__":
    alert_text = "2026-11-28 21:30:05 [ORA-1653] CRITICAL: tablespace USERS_DATA at 94% on PROD01"
    pattern = r"tablespace\s+(?P<target>[A-Z0-9_]+)\s+at\s+(?P<pct>\d+)%"

    print ("output",regex_match(alert_text,pattern))

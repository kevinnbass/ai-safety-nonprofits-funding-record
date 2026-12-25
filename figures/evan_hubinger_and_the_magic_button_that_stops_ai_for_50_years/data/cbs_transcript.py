"""Takes the transcript out of a saved copy of CBS's page.  python3 -I data/cbs_transcript.py PAGE.html > cbs_extended_transcript.txt"""
import json,re,sys
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
for x in re.findall('(?s)<script type="application/ld.json">(.*?)</script>',t):
    o=json.loads(x)
    if isinstance(o,dict) and o.get('transcript'): print(o['transcript'].strip()); break

import sqlite3

conn = sqlite3.connect('index.sqlite')
cur = conn.cursor()

# Load senders: id -> email
cur.execute('SELECT id, sender FROM Senders')
senders = {row[0]: row[1] for row in cur}

# Load messages with sent_at
cur.execute('SELECT id, guid, sender_id, subject_id, sent_at FROM Messages')
messages = {}
for row in cur:
    messages[row[0]] = {
        'guid': row[1],
        'sender_id': row[2],
        'subject_id': row[3],
        'sent_at': row[4]
    }

print("Loaded messages=", len(messages), "senders=", len(senders))

# Count messages by org
sendorgs = {}
for mid, msg in messages.items():
    sid = msg['sender_id']
    if sid not in senders:
        continue
    email = senders[sid]
    pieces = email.split("@")
    if len(pieces) != 2:
        continue
    dns = pieces[1]
    sendorgs[dns] = sendorgs.get(dns, 0) + 1

# Top 10 orgs
orgs = sorted(sendorgs, key=sendorgs.get, reverse=True)[:10]
print("Top 10 Organizations")
print(orgs)

# Count per year per org
counts = {}
years = []

for mid, msg in messages.items():
    sid = msg['sender_id']
    if sid not in senders:
        continue
    email = senders[sid]
    pieces = email.split("@")
    if len(pieces) != 2:
        continue
    dns = pieces[1]
    if dns not in orgs:
        continue

    sent_at = msg['sent_at']
    if sent_at is None:
        continue
    year = sent_at[:4]
    if not year.isdigit():
        continue

    if year not in years:
        years.append(year)

    key = (year, dns)
    counts[key] = counts.get(key, 0) + 1
    tkey = (year, 'total')
    counts[tkey] = counts.get(tkey, 0) + 1

years.sort()

# Write gline.js with numeric years
fhand = open('gline.js', 'w')
fhand.write("gline = [ ['Year'")
for org in orgs:
    fhand.write(",'" + org + "'")
fhand.write("]")

for year in years:
    fhand.write(",\n[" + str(int(year)))
    for org in orgs:
        key = (year, org)
        val = counts.get(key, 0)
        fhand.write("," + str(val))
    fhand.write("]")

fhand.write("\n];\n")
fhand.close()

print("Output written to gline.js")
print("Open gline.htm to visualize the data")

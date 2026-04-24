with open('demo_cli.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix anomaly reason labels
content = content.replace("'reason': '',", "'reason': 'DuplicateCharge',")

# Fix competitor names
content = content.replace("'name': '-5G'", "'name': 'ChinaMobile-5G'")
content = content.replace("'name': '-tianyi'", "'name': 'ChinaTelecom-Tianyi'")
content = content.replace("'name': '-wopai'", "'name': 'ChinaUnicom-Wopai'")

with open('demo_cli.py', 'w', encoding='utf-8') as f:
    f.write(content)
print('Fixed display labels')

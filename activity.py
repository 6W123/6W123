import re
from pathlib import Path
from urllib.request import urlopen

html = urlopen('https://github.com/users/6W123/contributions', timeout=30).read().decode()
days = {}
for row, col, count in re.findall(r'<tool-tip[^>]*for="contribution-day-component-(\d+)-(\d+)"[^>]*>\s*(No|[\d,]+) contributions? on', html):
    days[int(col), int(row)] = 0 if count == 'No' else int(count.replace(',', ''))
if len(days) < 365 or len(days) != html.count('data-date='):
    raise ValueError('Incomplete contribution calendar')

svg = ['<svg xmlns:xlink="http://www.w3.org/1999/xlink" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 282" font-family="monospace">',
       '<rect width="960" height="282" rx="18" fill="#10132f"/>']
stats = [('CONTRIBUTIONS', sum(days.values())), ('ACTIVE DAYS', sum(v > 0 for v in days.values())), ('BEST DAY', max(days.values()))]
for i, (label, value) in enumerate(stats):
    x = 34 + i * 306
    svg.append(f'<text x="{x}" y="36" fill="#c6b9fa" font-size="15" letter-spacing="2">{label}</text>'
               f'<text x="{x}" y="81" fill="#ffbf94" font-size="38" font-weight="bold">{value}</text>')
cols = max(x for x,y in days) + 1
step = 892 / cols
path = []
for x in range(cols):
    for y in (range(7) if x % 2 == 0 else reversed(range(7))):
        px, py = round(34 + step*x), 106 + 17*y
        path.append(f'{px+6},{py+6}')
        if (x,y) not in days:
            continue
        v = days[x,y]
        svg.append(f'<rect x="{px}" y="{py}" width="13" height="13" rx="3" fill="#2b2c51"/>')
        if v:
            t = (len(path)-1)/(cols*7-1)
            color = ['#9e85f9','#ce86db','#ff907e','#ffdc99'][min(3,v.bit_length()-1)]
            svg.append(f'<rect x="{px}" y="{py}" width="13" height="13" rx="3" fill="{color}">'
                       f'<animate attributeName="opacity" values="1;0;1" keyTimes="0;0.02;1" begin="{t*22:.3f}s" dur="22s" repeatCount="indefinite"/></rect>')
route = 'M'+' L'.join(path)
svg.append(f'<path id="route" d="{route}" fill="none" stroke="none"/>')
for j in reversed(range(10)):
    fill = '#fff2cb' if j == 0 else '#ff907e' if j < 4 else '#bc87f4'
    svg.append(f'<rect x="-7" y="-7" width="14" height="14" rx="5" fill="{fill}" opacity="{1-j*.085:.2f}">'
               f'<animateMotion dur="22s" begin="{j*.059}s" repeatCount="indefinite"><mpath xlink:href="#route"/></animateMotion></rect>')
svg.append('<text x="34" y="258" fill="#b9b7de" font-size="14" letter-spacing="2">6W123 / GITHUB CONTRIBUTIONS</text></svg>')
Path('activity.svg').write_text('\n'.join(svg), encoding='utf-8')


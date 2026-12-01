# 블로그(five7963) 새 글을 홈페이지 '파이브 소식'에 자동으로 넣기.
# 깃허브가 매시간 실행 → 바뀐 게 있으면 index.html 을 고쳐 다시 올림.
# 맨 위 = 고정 추천 글(PINNED, 여러 개 가능). 제목은 블로그에서 가져옴. 그 아래 최신 글 COUNT개. (12/1 sky: 고정 2 + 자동 2)
import re, sys, html, urllib.request, email.utils, xml.etree.ElementTree as ET

BLOG = 'five7963'
PINNED = ['224493731433', '224493356317', '224466115408']      # 고정 추천 글 번호들 (위에서부터 순서대로)
# 12/1 sky: 매달 새 '수업곡 안내' 글이 올라오면 첫 번째 고정 칸을 그 글로 자동 교체 (제목에 이 말이 있는 가장 최신 글)
AUTO_FIRST = '수업곡'
COUNT = 1                        # 고정 글 아래 최신 글 개수
INDEX = sys.argv[2] if len(sys.argv) > 2 else 'index.html'

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (site news updater)'})
    return urllib.request.urlopen(req, timeout=20).read()

def posts(xml_bytes):
    out = []
    for it in ET.fromstring(xml_bytes).iter('item'):
        link = (it.findtext('link') or '').strip()
        m = re.search(r'/(\d{9,})', link)
        if not m: continue
        d = email.utils.parsedate_to_datetime(it.findtext('pubDate'))
        out.append({'no': m.group(1), 'title': (it.findtext('title') or '').strip(), 'date': d.strftime('%Y.%m')})
    return out

def li(p):
    return ('        <li><a href="https://blog.naver.com/%s/%s" target="_blank" rel="noopener"><em>%s</em><strong>%s</strong></a></li>\n'
            % (BLOG, p['no'], p['date'], html.escape(p['title'])))

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else 'https://rss.blog.naver.com/%s.xml' % BLOG
    data = open(src, 'rb').read() if not src.startswith('http') else get(src)
    ps = posts(data)
    if not ps:
        print('글이 없음 → 그대로 둠'); return
    page = open(INDEX, encoding='utf-8').read()
    m = re.search(r'<!--NEWS-->(<ul class="x-news">)(.*?)(</ul>)<!--/NEWS-->', page, re.S)
    if not m:
        print('소식 자리 없음'); return
    pins = []
    auto = next((p for p in ps if AUTO_FIRST and AUTO_FIRST in p['title']), None)  # RSS는 최신 글부터
    if auto: PINNED[0] = auto['no']
    for no in PINNED:
        pin = next((p for p in ps if p['no'] == no), None)
        if not pin:  # RSS에 없으면 지금 홈페이지에 있던 그 글 줄을 그대로 씀
            old = re.search(r'<li><a href="https://blog\.naver\.com/%s/%s".*?<em>(.*?)</em><strong>(.*?)</strong>' % (BLOG, no), m.group(2), re.S)
            if old: pin = {'no': no, 'date': old.group(1), 'title': html.unescape(old.group(2))}
        if pin: pins.append(pin)
    rows = [li(p) for p in pins] + [li(p) for p in ps if p['no'] not in PINNED and not (AUTO_FIRST and AUTO_FIRST in p['title'])][:COUNT]  # 지난달 수업곡 글은 빼기
    new = '<!--NEWS-->' + m.group(1) + '\n' + ''.join(rows) + '      ' + m.group(3) + '<!--/NEWS-->'
    if new == m.group(0):
        print('바뀐 글 없음'); return
    open(INDEX, 'w', encoding='utf-8').write(page[:m.start()] + new + page[m.end():])
    print('소식 갱신:', len(rows), '줄')

main()

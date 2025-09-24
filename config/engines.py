def search_google(query, session, limit=10, rl=None):
    headers = {"User-Agent": USER_AGENT,"Accept-Language":"en-US,en;q=0.9"}
    params = {"q":query,"num":min(limit,10),"hl":"en"}
    r = get_with_retries(session,"https://www.google.com/search",headers=headers,params=params,rl=rl)
    soup = BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for g in soup.select('div.g'):
        a=g.select_one('a')
        if not a: continue
        href=a.get('href')
        if href.startswith('/url?'):
            qs=parse_qs(urlsplit(href).query)
            href=qs.get('q',[href])[0]
        title=(a.get_text() or g.get_text()).strip()
        if href and href not in seen and href.startswith('http'):
            seen.add(href)
            results.append((title,href))
            if len(results)>=limit: break
    return results

def search_bing(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT,"Accept-Language":"en-US,en;q=0.9"}
    params={"q":query,"count":min(limit,50)}
    r=get_with_retries(session,"https://www.bing.com/search",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for li in soup.select('li.b_algo')[:limit]:
        a=li.select_one('h2 > a')
        if not a: continue
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen:
            seen.add(href)
            results.append((title,href))
    return results

def search_duckduckgo(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"q":query}
    r=get_with_retries(session,"https://html.duckduckgo.com/html",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for a in soup.select('a.result__a')[:limit]:
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen:
            seen.add(href)
            results.append((title,href))
    return results

def search_yahoo(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"p":query}
    r=get_with_retries(session,"https://search.yahoo.com/search",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for item in soup.select('div#web ol li')[:limit]:
        a=item.select_one('a')
        if not a: continue
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen:
            seen.add(href)
            results.append((title,href))
    return results

def search_yandex(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"text":query}
    r=get_with_retries(session,"https://yandex.com/search/",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for li in soup.select('li.serp-item')[:limit]:
        a=li.select_one('a.link') or li.select_one('a')
        if not a: continue
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen and href.startswith('http'):
            seen.add(href)
            results.append((title,href))
    return results

def search_baidu(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"wd":query}
    r=get_with_retries(session,"https://www.baidu.com/s",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for div in soup.select('div.result, div.result-op')[:limit]:
        a=div.select_one('a')
        if not a: continue
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen and href.startswith('http'):
            seen.add(href)
            results.append((title,href))
    return results

def search_ask(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"q":query}
    r=get_with_retries(session,"https://www.ask.com/web",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for div in soup.select('div.PartialSearchResults-item')[:limit]:
        a=div.select_one('a')
        if not a: continue
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen and href.startswith('http'):
            seen.add(href)
            results.append((title,href))
    return results

def search_naver(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"query":query}
    r=get_with_retries(session,"https://search.naver.com/search.naver",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for a in soup.select('a._sp_each_title')[:limit]:
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen:
            seen.add(href)
            results.append((title,href))
    return results

def search_aol(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"q":query}
    r=get_with_retries(session,"https://search.aol.com/aol/search",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for div in soup.select('div.algo')[:limit]:
        a=div.select_one('a')
        if not a: continue
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen:
            seen.add(href)
            results.append((title,href))
    return results

def search_seznam(query, session, limit=10, rl=None):
    headers={"User-Agent":USER_AGENT}
    params={"q":query}
    r=get_with_retries(session,"https://www.seznam.cz/",headers=headers,params=params,rl=rl)
    soup=BeautifulSoup(r.text,"html.parser")
    results=[]
    seen=set()
    for a in soup.select('a')[:limit]:
        href=a.get('href')
        title=a.get_text().strip()
        if href and href not in seen:
            seen.add(href)
            results.append((title,href))
    return results

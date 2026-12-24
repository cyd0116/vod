"""
@header({
  searchable: 1,
  filterable: 1,
  quickSearch: 1,
  title: '98直播吧',
  lang: 'hipy'
})
"""

#coding=utf-8
import sys
import os
sys.path.append('..')
from base.spider import Spider
import json
import time
import base64
import re
import gzip
import zlib
import ssl
import hashlib
from urllib import request, parse
import urllib
import urllib.request
import urllib.parse
import threading
from datetime import date, timedelta

WB_COOKIE = ""
_WB_VISITOR_TTL = 6 * 3600.0
_WB_GUEST_SEED = ("SUB=_2AkMeJP8Xf8NxqwFRmvgSxGzgaYt_ywnEieKoeA7MJRMxHRl-yT9yqmA"
        "-tRB6NaTR-GJY1djk6b5VjY9MPpwVOxMEBWGC; "
        "UOR=,,spr_auto_trackid_82c968a765a1ab22; "
        "ULV=1782713927804:5:1:1:621843226410.2014.1782713927800:1774947864800; "
        "XSRF-TOKEN=UatmgmGRWV7vS_7p71gusbx6; "
        "WBPSESS=9-DrhgMbGnVf8No6y5BLAaoQx2gzc6JWLlqr8Q86_7BcF3j9kVsmU7K3J3Us6hZPh_H2YI8i_9EDxItUbWpnWhF4Le62I4RbRdhDW"
        "-OLr9a884TgdEcPUcBDRf09dIzf76hcMG0vlm1PcUz-e0GDnyHuyjVKe7xJspWGSht9vS0=; "
        "PC_TOKEN=2939b08986")

PARSES_INLINE = []      # ★ 不内置任何解析：全部从订阅 ext.parses / SUBSCRIBE_URLS 读
SUBSCRIBE_URLS = []
PARSES_FILE = ""
PARSE_INDEX = -1
PARSE_PROBE = True
PARSE_PROBE_ALL = True
PARSE_PROBE_TIMEOUT = 2
PARSE_PROBE_WORKERS = 6
PARSE_DEAD_USE_SHELL = True      # 老链路用：全不可达交壳
SHELL_FIRST = True               # ★★ 默认：直取失败一律先交 OK影视 壳子自带解析
PARSE_ON_RETRY = True           # ★★ 默认：同一集重试时才试订阅 ext.parses 全量
PARSE_ADDR_FALLBACK = False     # 默认：不丢解析网页地址给播放器
SHELL_PARSE_FALLBACK = True      # ★ 默认：壳子解析总兜底开启
PARSE_URL_ENCODE = False
PARSE_AS_SNIFF = False

OFFICIAL_SNIFF_PREFIX = ""   # 留空 = 走壳解析池；填 "video://" 走 B
OFFICIAL_PAGE_HINT = False
OFFICIAL_ADD_FLAG = True     # 回传 flag=qq/iqiyi…，帮壳匹配解析项 ext.flag
OFFICIAL_JX = True

OFFICIAL_CLEAN = True          # ★ 交壳零 msg（必须开）
OFFICIAL_RETRY_PARSES = False  # ★ 不需要「再点一次」
OFFICIAL_AUTO_HTTPS = False    # ★ 默认关：官方页不抢先探测，顺序交给壳
OFFICIAL_HTTPS_ONLY = True     # 仅在显式开启 AUTO_HTTPS 时生效
OFFICIAL_AUTO_TIMEOUT = 2

SITE = "https://m.98zb.com"
BASES = ["https://m.98zb.com", "https://m.98zhibo.com",
         "https://www.98zhibo.com", "https://www.98zb.com"]

SHOW_CATS = ["nba", "zuqiu", "cba", "zonghe"]
_FALLBACK_TID = "zuqiu"       # 旧缓存请求 today / 未知 tid → 回落足球录像

NBA_ONLY_GUOYU = False      # ★ 全量显示分支：删除国语回放筛选
GUOYU_ONLY_CATS = {"nba"}     # 想让别的分类也过滤，加 zuqiu / cba / zonghe
GUOYU_CHECK_LIMIT = 30        # 每页最多校验条数（启动/分类提速）
GUOYU_WORKERS = 8             # 并发抓详情页数
GUOYU_TIMEOUT = 2             # 单条详情超时（秒）：分类最多等 8 秒，不再拖垮壳
GUOYU_RETRY = 0               # 不重试：一次抓不到按标题兜底，避免整批翻倍等待
GUOYU_TOTAL_TIMEOUT = 8       # 硬保护：点一次分类最多 8 秒
GUOYU_ALT = True              # ★ 允许换 BASES 备用域名，主域被拦也能抓到

NBA_RECENT_ON = False       # ★ 全量显示分支：不做近三天限制，显示全部日期
RECENT_ONLY_CATS = {"nba"}    # 只作用于 NBA；想给足球也加就加 "zuqiu"
NBA_RECENT_DAYS = 3           # 含当天：今天 / 昨天 / 前天
NBA_RECENT_KEEP_NODATE = False
_TODAY_OVERRIDE = None        # 仅回归测试注入用；设备端永远是 None=当天

HOME_SHOW_NBA = True
HOME_NBA_SYNC_CAT = True      # ★ 默认：与 NBA 分类页完全一致（含国语回放校验）
HOME_NBA_LIMIT = 0            # 0 = 不裁剪，完全跟随分类页；>0 才截断
HOME_NBA_CACHE_ONLY = True    # ★ 首页主线程绝不【同步】抓网（防壳失去响应）

HOME_WARM_ON = True            # False = 回到「启动空推荐、点分类才有」的排障行为
HOME_WARM_WAIT = 0.8           # 主线程最多等待秒数；站点极慢可调 1.2，仍远低于旧版

HOME_NBA_TIMEOUT = 2
HOME_NBA_RECENT = True

_CATS = [
    ("today",    "今日视频", ""),
    ("live",     "直播",     ""),
    ("nba",      "NBA录像",  "/nbalx/"),
    ("zuqiu",    "足球录像", "/zqlx/"),
    ("cba",      "CBA录像",  "/cbalx/"),
    ("zonghe",   "综合录像", "/zhlx/"),
    ("nbajj",    "NBA集锦",  "/nbajj/"),
    ("zuqiujj",  "足球集锦", "/zqjj/"),
    ("cbajj",    "CBA集锦",  "/cbajj/"),
    ("nbaqx",    "篮球球星", "/nbaqx/"),
    ("zuqiuqx",  "足球球星", "/zqqx/"),
    ("nba2",     "NBA",      "/nba/"),
    ("zuqiu2",   "足球",     "/zuqiu/"),
    ("cba2",     "CBA",      "/cba/"),
    ("zonghe2",  "综合",     "/zonghe/"),
    ("mobile",   "手机版",   "/"),
]
_CAT_NAME = dict((k, n) for k, n, _p in _CATS)
_VISIBLE_CATS = [c for c in _CATS if c[0] in set(SHOW_CATS)]

_CAT_FALLBACKS = {
    "nba":    ["/nbalx/", "/nbalx/list_175_1.html", "/nba/"],
    "zuqiu":  ["/zqlx/", "/zqlx/list_208_1.html", "/football/"],
    "cba":    ["/cbalx/", "/cbalx/list_180_1.html", "/cba/"],
    "zonghe": ["/zhlx/", "/zhlx/list_196_1.html", "/zonghe/"],
}

def _norm(s):
    return re.sub(r'[\s\W_]+', '', str(s or '')).lower()

_UA = ("Mozilla/5.0 (Linux; Android 11) AppleWebKit/537.36 "
       "(KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36")
_WB_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
          "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

_HREF_RE = re.compile(
    r'<a\b[^>]*?href\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))[^>]*>([\s\S]*?)</a>', re.I)
_TAG_RE = re.compile(r'<[^>]+>')
_MEDIA_RE = re.compile(
    r'https?://[^\s"\'<>\\)]+\.(?:m3u8|mp4|flv|m4v)(?:\?[^\s"\'<>\\)]*)?', re.I)
_EP_SKIP = re.compile(
    r'统计|公众号|QQ群|淘宝|京东|优惠|电影票|小程序|上一篇|下一篇|'
    r'更多|首页|末页|下一页|友情链接|免责', re.I)

_OFFICIAL_PAGE = re.compile(
    r'(?:^|\.)(?:v\.qq|sports\.qq|qq|iqiyi|youku|mgtv|pptv|le|sohu|'
    r'miguvideo|migu|kandian)\.com(?::\d+)?$', re.I)

_OFFICIAL_HOSTS = (r'(?:[a-z0-9-]+\.)*'
                   r'(?:v\.qq|sports\.qq|qq|iqiyi|youku|mgtv|pptv|le|sohu|'
                   r'miguvideo|migu|kandian)\.com')
_OFFICIAL_URL_RE = re.compile(
    r'https?://' + _OFFICIAL_HOSTS + r'(?::\d+)?(?:/[^\s"\'<>\\)]*)?', re.I)

_OFFICIAL_GROUP = re.compile(
    r'腾讯|爱奇艺|奇艺|优酷|咪咕|芒果|PPTV|乐视|搜狐|原声',
    re.I)

DROP_HIGHLIGHTS = True
_HIGHLIGHT_SKIP = re.compile(
    r'集锦|锦集|集绵|精华|十佳|五佳|高光|花絮|纯享|看点|'
    r'混剪|剪辑|盘点|进球集锦|集锦回放|精华回放|'
    r'精彩(?:瞬间|镜头|回放|时刻|集锦|球|十佳|进球)|'
    r'TOP\s*\d+|highlights?|condensed', re.I)

_ctx = ssl.create_default_context()
_ctx.check_hostname = False
_ctx.verify_mode = ssl.CERT_NONE

_G = {"home": None, "learned": False, "cat_url": {},
      "wb_visitor": "", "wb_visitor_ts": 0.0, "wb_log": [],
      "cfg_parses": [], "parses": None, "parses_note": "",
      "parse_ext": {}, "sub_urls": [], "ext_subs": [], "cfg_files": [],
      "sub_parses": None, "sub_note": "", "sub_key": "",
      "parse_cursor": 0, "parse_last": {}, "parse_used": "",
      "parse_probe_log": [], "parse_round": 0, "parse_dead": False,
      "shell_turn": {},      # 非官方页：0→先壳 / 1→下轮试订阅parses
      "official_turn": {},   # 兼容保留
      "official_trace": [],  # ★ 上一次官方线路「还原真实官方页」的链路日志
      "guoyu_cache": {},    # ★ 详情页是否有「国语回放」分组（只缓存 True/False）
      "guoyu_stat": {},     # ★ 本轮校验统计 + 逐条判定
      "nba_page": None,     # ★ 已抓到的 NBA 栏目页（首页推荐复用，零重复请求）
      "nba_final": None,    # ★ NBA 分类页【最终列表】→ 推荐页逐条复用，完全一致
      "nba_rev": 0,        # ★ NBA 分类页成功刷新次数（每次 +1）
      "home_rev": -1,      # ★ 「更新推荐」上次同步到的分类版本号
      "home_sync": False,   # ★ 推荐页调用中：栏目页抓到即停，少发请求
      "home_nba": None,     # ★ 「更新推荐」上次返回快照（仅供自检显示）
      "title_full": {},     # ★ href -> 完整原名（详情页/搜索用，短名不丢信息）
      "warm_started": False}  # ★ 后台预热线程已启动（整个进程只 1 个）

_WARM_LOCK = threading.Lock()
_WARM_EVT = threading.Event()

def _start_warm(spider):
    """壳启动即异步预热「更新推荐」：只起 1 个 daemon 线程跑完整
    categoryContent("nba", 1)，结果由它写入 _G["nba_final"]。

    ★ 为什么能同时满足「启动即有」+「加载快」：
      · 所有网络都在后台线程，主线程（壳 UI）零阻塞；
      · homeVideoContent 最多等 HOME_WARM_WAIT 秒，站点不通也立即返回；
      · 与分类页共用同一套逻辑，nba_final 是唯一真相，一致性不破；
      · 不写任何本地文件、不起服务、无需额外进程，随壳进程生命周期结束。
    ★ 幂等：init 与 homeContent 都会调，锁保证只启 1 次。
    """
    if not HOME_WARM_ON or _G.get("warm_started"):
        return
    with _WARM_LOCK:
        if _G.get("warm_started"):
            return
        _G["warm_started"] = True

        def _run():
            try:
                spider.categoryContent("nba", 1, False, {})
            except Exception:
                pass
            finally:
                try:
                    _WARM_EVT.set()
                except Exception:
                    pass

        try:
            t = threading.Thread(target=_run, name="zb98-warm", daemon=True)
            t.start()
        except Exception:
            _G["warm_started"] = False
            _WARM_EVT.set()

def _host(u):
    try:
        return urllib.parse.urlsplit(u).netloc.lower()
    except Exception:
        return ""

def _is98(u):
    h = _host(u)
    return ("98zb.com" in h) or ("98zhibo.com" in h) or (not h)

def _is_weibo(u):
    return bool(re.search(r'(^|\.)weibo\.(com|cn)$|weibocdn\.com$',
                          _host(u), re.I))

def _unesc(s):
    s = str(s or "")
    for a, b in (("\\/", "/"), ("\\u002F", "/"), ("\\u003A", ":"),
                 ("&amp;", "&"), ("&quot;", '"'), ("&#39;", "'")):
        s = s.replace(a, b)
    return s

def _text(s):
    return re.sub(r"\s+", " ", _unesc(_TAG_RE.sub(" ", str(s or "")))).strip()

def _abs(u, base=""):
    u = _unesc((u or "").strip())
    if not u or u.startswith(("javascript:", "mailto:", "#")):
        return ""
    if u.startswith("//"):
        return "https:" + u
    if u.startswith("http"):
        return u
    return urllib.parse.urljoin(base or SITE + "/", u)

def _links(html, base=""):
    out = []
    for a, b, c, inner in _HREF_RE.findall(html or ""):
        u = _abs(a or b or c or "", base)
        if u:
            out.append((u, _text(inner)))
    return out

def _enc(s):
    return "u" + base64.urlsafe_b64encode(
        str(s or "").encode("utf-8", "ignore")).decode("ascii").rstrip("=")

def _dec(s):
    s = str(s or "").strip()
    if "$" in s:
        s = s.split("$", 1)[1].strip()
    if s.startswith("u") and len(s) > 1:
        try:
            return base64.urlsafe_b64decode(
                s[1:] + "=" * (-len(s[1:]) % 4)).decode("utf-8", "ignore")
        except Exception:
            return s
    return s

def _decode(raw, ct):
    m = re.search(r"charset=([\w-]+)", ct or "", re.I)
    enc = m.group(1).lower() if m else ""
    if not enc:
        m = re.search(r'charset\s*=\s*["\']?([\w-]+)',
                      raw[:2048].decode("ascii", "ignore"))
        enc = m.group(1).lower() if m else "utf-8"
    if enc in ("gb2312", "gbk"):
        enc = "gb18030"
    try:
        s = raw.decode(enc, errors="ignore")
    except Exception:
        s = raw.decode("utf-8", errors="ignore")
    if s.count("\ufffd") > 20:
        try:
            s2 = raw.decode("gb18030", errors="ignore")
            if s2.count("\ufffd") < s.count("\ufffd"):
                s = s2
        except Exception:
            pass
    return s

def _fetch(url, ref=None, timeout=5, alt=True, extra_headers=None):
    """返回 (html, final_url)。只在用户点分类/详情/播放时调用。
    extra_headers 用于订阅 parses 里自带的 ext/header。"""
    url = _abs(url)
    if not url:
        return "", ""
    cands = [url]
    if alt and _is98(url):
        sp = urllib.parse.urlsplit(url)
        for b in BASES[1:2]:
            bh = urllib.parse.urlsplit(b)
            if bh.netloc and bh.netloc != sp.netloc:
                cands.append(urllib.parse.urlunsplit(
                    (sp.scheme or "https", bh.netloc, sp.path, sp.query, "")))
    for cu in cands:
        try:
            hd = {"User-Agent": _UA,
                  "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                  "Accept-Language": "zh-CN,zh;q=0.9",
                  "Accept-Encoding": "gzip, deflate",
                  "Referer": ref or (SITE + "/"),
                  "Connection": "close"}
            if isinstance(extra_headers, dict):
                for _k, _v in extra_headers.items():
                    try:
                        hd[str(_k)] = str(_v)
                    except Exception:
                        pass
            req = urllib.request.Request(cu, headers=hd)
            op = urllib.request.build_opener(
                urllib.request.ProxyHandler({}),
                urllib.request.HTTPSHandler(context=_ctx))
            with op.open(req, timeout=timeout) as r:
                raw = r.read()
                ce = (r.headers.get("Content-Encoding") or "").lower()
                if ce == "gzip":
                    raw = gzip.decompress(raw)
                elif ce == "deflate":
                    try:
                        raw = zlib.decompress(raw)
                    except Exception:
                        raw = zlib.decompress(raw, -zlib.MAX_WBITS)
                return _decode(raw, r.headers.get("Content-Type") or ""), r.geturl()
        except Exception:
            continue
    return "", ""

def _clean(t):
    t = _text(t)
    return re.sub(r"\s*[-_|]\s*98直播吧.*$", "", t).strip()[:90]

_GUOYU_POS = re.compile(
    r"国语\s*回放|\[\s*国语(?:回放)?\s*\]|【\s*国语(?:回放)?\s*】|"
    r"中文解说|国语解说|微博回放|微博", re.I)
_GUOYU_OFF = re.compile(
    r"腾讯|原声|爱奇艺|优酷|咪咕|migu|iqiyi|youku|mgtv|芒果", re.I)
_WB_POST_RE = re.compile(
    r"https?://(?:m\.)?weibo\.(?:com|cn)/\d+/[A-Za-z0-9]+"
    r"|https?://m\.weibo\.cn/(?:status|detail)/", re.I)

def _title_guoyu_hint(t):
    """抓不到详情页时的标题兜底：True=明确有 / False=明确只有官方页 / None=看不出。"""
    s = str(t or "")
    if _GUOYU_POS.search(s):
        return True
    if _GUOYU_OFF.search(s):
        return False
    return None

SHORT_TITLE = True          # 关掉 = 恢复原来的完整标题

_SHORT_DATE = re.compile(
    r"20\d{2}年\d{1,2}月\d{1,2}日|\d{1,2}月\d{1,2}日|"
    r"20\d{2}[-/]\d{1,2}[-/]\d{1,2}|\d{1,2}[-/]\d{1,2}")
_SHORT_VS = re.compile(
    r"([\u4e00-\u9fa5A-Za-z0-9]{1,10})\s*(?:vs|VS|Vs|vS|对阵)\s*"
    r"([\u4e00-\u9fa5A-Za-z0-9]{1,10})")

def _short_title(t):
    """把 98 的长标题压成「日期 + 对阵」；抽不到就退化为前半截，绝不空。"""
    s = str(t or "").strip()
    if not SHORT_TITLE or not s:
        return s
    d = _SHORT_DATE.search(s)
    v = _SHORT_VS.search(s)
    date = re.sub(r"^20\d{2}年", "", d.group(0)) if d else ""
    game = (v.group(1) + "vs" + v.group(2)) if v else ""
    if date and game:
        return (date + " " + game)[:26]
    if game:
        return game[:26]
    if date:
        rest = s.replace(date, "", 1).strip(" ·-_[]【】")
        return (date + " " + rest)[:22].strip() or date
    return s[:22].strip() or s

def _candidate_files():
    """★ 不扫描本机目录。只认【显式指定】的订阅文件：
       ① PARSES_FILE（py 顶部常量）
       ② ext 里带进来的本机订阅路径（subscribe / parses_file / configFile）
       ③ SUBSCRIBE_URLS 是网络地址，由 _pull_subscribe 单独处理
    """
    out = []
    raw = [str(PARSES_FILE or "").strip()] + \
          [str(x) for x in (_G.get("cfg_files") or [])]
    for p in raw:
        if not p:
            continue
        if p.startswith("file://"):
            p = p[7:]
        try:
            p = os.path.abspath(os.path.expanduser(p))
            if os.path.isfile(p) and p not in out:
                out.append(p)
        except Exception:
            pass
    return out

def _json_of(text):
    """纯文本 / base64 订阅 / 残缺 json 都尽力抠出 parses。"""
    text = (text or "").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except Exception:
        pass
    try:
        pad = "=" * (-len(text) % 4)
        return json.loads(base64.b64decode(text + pad).decode("utf-8", "ignore"))
    except Exception:
        pass
    m = re.search(r'"parses?"\s*:\s*(\[[\s\S]{0,200000}?\])', text, re.I)
    if m:
        try:
            return {"parses": json.loads(m.group(1))}
        except Exception:
            pass
    return None

def _maybe_sub_url(u):
    """判断是否是「点播订阅列表」地址（只收配置类，不收 jar/py/媒体）。"""
    if not isinstance(u, str):
        return ""
    u = u.strip()
    if not u.startswith(("http://", "https://")):
        return ""
    if re.search(r"\.(jar|py|mp4|m3u8|ts|apk|png|jpe?g)(?:\?|$)", u, re.I):
        return ""
    if re.search(r'[?&]url=\s*$', u, re.I):
        return ""
    if (u.lower().endswith((".json", ".txt")) or
            re.search(r"\.php|/api/|/vod|provide|subscribe|config|sub",
                      u, re.I)):
        return u
    return ""

def _collect_parses(obj, out, depth=0):
    """从配置对象里收集 (name, base_url)；顺带记录解析项自带的
    ext/header 请求头，以及配置里出现的订阅地址。"""
    if depth > 6:
        return
    if isinstance(obj, dict):
        for key in ("parses", "parse", "jx", "parser"):
            v = obj.get(key)
            if isinstance(v, (list, dict)):
                _collect_parses(v, out, depth + 1)
        for key in ("urls", "subscribe", "sub", "spider", "api"):
            v = obj.get(key)
            if isinstance(v, str):
                su = _maybe_sub_url(v)
                if su and su not in _G["sub_urls"]:
                    _G["sub_urls"].append(su)
            elif isinstance(v, list):
                for it in v[:20]:
                    if isinstance(it, str):
                        su = _maybe_sub_url(it)
                    elif isinstance(it, dict):
                        su = _maybe_sub_url(str(it.get("url") or ""))
                    else:
                        su = ""
                    if su and su not in _G["sub_urls"]:
                        _G["sub_urls"].append(su)
        for key in ("sites", "lives"):
            arr = obj.get(key)
            if isinstance(arr, list):
                for s in arr[:40]:
                    if isinstance(s, dict) and isinstance(s.get("parses"), list):
                        _collect_parses(s["parses"], out, depth + 1)
    elif isinstance(obj, list):
        for it in obj[:120]:
            if isinstance(it, str):
                u = it.strip()
                if u.startswith("http"):
                    out.append(("解析", u))
            elif isinstance(it, dict):
                u = str(it.get("url") or it.get("api") or "").strip()
                if u.startswith("http"):
                    out.append((str(it.get("name") or "解析")[:16], u))
                    for hk in ("ext", "header", "headers"):
                        hv = it.get(hk)
                        if isinstance(hv, dict):
                            clean = {}
                            for k, v in hv.items():
                                ks = str(k)
                                if ks.startswith(("Referer", "User-Agent",
                                                  "Cookie", "Origin",
                                                  "Accept")) and v:
                                    clean[ks] = str(v)
                            if clean:
                                _G["parse_ext"][u] = clean
                if isinstance(it.get("parses"), list):
                    _collect_parses(it["parses"], out, depth + 1)

def _cfg_texts(text):
    """把订阅内容展开成多个候选文本：原文 + 一层 base64 解码。"""
    texts = [text or ""]
    try:
        t = (text or "").strip()
        if len(t) > 40:
            dec = base64.b64decode(
                t + "=" * (-len(t) % 4)).decode("utf-8", "ignore")
            if dec and dec != t:
                texts.append(dec)
    except Exception:
        pass
    return texts

def _collect_loose(text, out):
    """兜底：从纯文本/行式订阅里抠出「以 url= 结尾」的解析地址。
    兼容 名称,http://x/?url= 与 http://x/api?key=..&url= 这类写法。"""
    s = _unesc(text or "")
    for m in re.finditer(
            r'https?://[^\s"\'<>,;)\]]{6,300}?(?:\?|&)(?:[^\s"\'<>,;)\]]*&)?'
            r'url=\s*(?=[\s"\'\],;)|<]|$)', s, re.I):
        u = m.group(0).strip()
        if u not in [x[1] for x in out]:
            out.append(("订阅", u))
    for line in s.splitlines()[:400]:
        parts = re.split(r"[,，|\s]+", line.strip())
        for seg in parts:
            seg = seg.strip()
            if seg.startswith("http") and re.search(r'[?&]url=\s*$', seg):
                nm = parts[0][:12] if parts and parts[0] != seg else "订阅"
                if seg not in [x[1] for x in out]:
                    out.append((nm, seg))

def _collect_from_text(text, out):
    """吃下 json / txt / base64 / 被包裹 / 行式 任意一种订阅格式。"""
    got = 0
    for t in _cfg_texts(text):
        obj = _json_of(t) if ('"' in t or "{" in t or "[" in t) else None
        if obj:
            one = []
            _collect_parses(obj, one)
            for item in one:
                if item[1] not in [x[1] for x in out]:
                    out.append(item)
                    got += 1
        _collect_loose(t, out)
    return got

def _pull_subscribe(urls, found, notes, limit=8):
    """★ 直接读「你在 OK影视 里填的订阅列表」URL。
    惰性、短超时、只拉一层；按 URL 列表做缓存 key，订阅改了会自动重拉。"""
    use = [u for u in urls if u][:limit]
    key = "|".join(use)
    if _G["sub_parses"] is not None and _G["sub_key"] == key:
        for item in _G["sub_parses"]:
            if item[1] not in [x[1] for x in found]:
                found.append(item)
        if _G["sub_parses"]:
            notes.append("订阅 %d 条(缓存)" % len(_G["sub_parses"]))
        return
    pulled = []
    ok = 0
    for u in use:
        try:
            body, _f = _fetch(u, timeout=3, alt=False)
            if not body:
                continue
            one = []
            _collect_from_text(body, one)
            for item in one:
                if item[1] not in [x[1] for x in pulled]:
                    pulled.append(item)
            ok += 1
        except Exception:
            continue
    _G["sub_parses"] = pulled
    _G["sub_key"] = key
    _G["sub_note"] = "订阅 %d 个 / 成功 %d 个" % (len(use), ok)
    for item in pulled:
        if item[1] not in [x[1] for x in found]:
            found.append(item)
    if pulled:
        notes.append("订阅 %d 条" % len(pulled))

def _get_parses():
    """返回 ([(name, url)...], 说明文字)。惰性汇总一次并缓存。

    ★ py 不再内置解析；来源全部是「你在 OK影视 里填的订阅列表」：
      init(extend) 的源配置/ext.parses（零网络，主通道）→ 订阅 URL(网络)
      → PARSES_FILE（仅显式指定单个文件时读，不做目录扫描）
    另保留 PARSES_INLINE 作为手动应急入口，默认留空。
    全程只在播放兜底时执行；首页/分类/自检不因它联网。
    """
    if _G["parses"] is not None:
        return _G["parses"], _G["parses_note"]
    found = []
    notes = []

    inline = PARSES_INLINE or []
    if isinstance(inline, str):
        _collect_from_text(inline, found)
    else:
        for it in list(inline):
            if isinstance(it, str):
                _collect_from_text(it, found)
            elif isinstance(it, dict):
                one = []
                _collect_parses([it], one)
                for x in one:
                    if x[1] not in [y[1] for y in found]:
                        found.append(x)
    if found:
        notes.append("内联 %d 条" % len(found))

    for name, u in (_G["cfg_parses"] or []):
        if u not in [x[1] for x in found]:
            found.append((name, u))
    if _G["cfg_parses"]:
        notes.append("源配置 %d 条" % len(_G["cfg_parses"]))

    for path in _candidate_files():
        try:
            if os.path.getsize(path) > 2048 * 1024:
                continue
            with open(path, "rb") as fp:
                txt = fp.read().decode("utf-8", "ignore")
            before = len(found)
            _collect_from_text(txt, found)
            if len(found) > before:
                notes.append("%s: +%d 条" %
                             (os.path.basename(path), len(found) - before))
        except Exception:
            continue

    subs = []
    for group in (SUBSCRIBE_URLS or [], _G["ext_subs"] or [],
                  _G["sub_urls"] or []):
        for u in group:
            if isinstance(u, str) and u.strip() and u.strip() not in subs:
                subs.append(u.strip())
    _G["sub_urls"] = subs
    if subs:
        _pull_subscribe(subs, found, notes)

    seen, uniq = set(), []
    for name, u in found:
        if u and u not in seen:
            seen.add(u)
            uniq.append((name, u))
    _G["parses"] = uniq
    _G["parses_note"] = ("；".join(notes) if notes else "未找到 parses") + \
                        "（%s）" % (_G["sub_note"] or "无订阅URL")
    return _G["parses"], _G["parses_note"]

def _parse_join(base, page):
    """把解析接口与原始播放页拼成壳可直接打开的地址。"""
    u = str(base or "").strip()
    if not u.startswith("http"):
        return ""
    tgt = (urllib.parse.quote(page, safe="") if PARSE_URL_ENCODE
           else str(page or ""))
    if "{url}" in u:
        return u.replace("{url}", tgt)
    if re.search(r'[?&](?:url|v|play|link)=$', u, re.I) or u.endswith("="):
        return u + tgt
    if "?" in u:
        return u + "&url=" + tgt
    return u + "?url=" + tgt

def _probe_extract(body):
    """从解析接口响应里抠出可直接播放的地址（JSON 字段或明文媒体串）。"""
    s = _unesc(body or "")
    for key in ("url", "playUrl", "play_url", "m3u8", "mp4", "video", "data"):
        for mm in re.finditer(r'"%s"\s*:\s*"([^"]{8,900})"' % key, s, re.I):
            u = _abs(_unesc(mm.group(1)))
            if u.startswith("http") and _MEDIA_RE.search(u):
                return u
    m = _MEDIA_RE.search(s)
    return m.group(0) if m else ""

def _probe_one(i, name, base, page):
    """请求单条解析接口，返回 (编号, 名称, 直链, 结果文字)。"""
    joined = _parse_join(base, page)
    if not joined:
        return i, name, "", "[%d]%s 地址无效" % (i, name)
    try:
        ext = (_G.get("parse_ext") or {}).get(base)
        body, _f = _fetch(joined, ref=page, timeout=PARSE_PROBE_TIMEOUT,
                          alt=False, extra_headers=ext)
    except Exception:
        body = ""
    if not body:
        return i, name, "", "[%d]%s 超时/不可达" % (i, name)
    direct = _probe_extract(body)
    if direct:
        return i, name, direct, "[%d]%s ★命中直链" % (i, name)
    return i, name, "", "[%d]%s 有响应但无直链(len=%d)" % (i, name, len(body))

def _probe_parse_all(ps, page, start):
    """★ 并行请求「全部」解析接口，一条都不漏；按配置环形顺序选第一个
    返回有效直链的。ThreadPoolExecutor 不可用时自动退回串行全量尝试。"""
    n = len(ps)
    order = [(start + k) % n for k in range(n)]
    results = []
    try:
        from concurrent.futures import ThreadPoolExecutor
        workers = 0
        try:
            workers = max(1, min(int(PARSE_PROBE_WORKERS), n))
        except Exception:
            workers = min(4, n)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_probe_one, i, ps[i][0], ps[i][1], page)
                    for i in order]
            for f in futs:
                try:
                    results.append(f.result())
                except Exception:
                    pass
    except Exception:
        results = [_probe_one(i, ps[i][0], ps[i][1], page) for i in order]

    by_i = dict((r[0], r) for r in results)
    logs = []
    for i in order:
        r = by_i.get(i)
        logs.append(r[3] if r else "[%d]%s 未执行" % (i, ps[i][0]))
    hit = -1
    direct = ""
    for i in order:                 # 按配置顺序选，不是按谁先返回
        r = by_i.get(i)
        if r and r[2]:
            hit, direct = i, r[2]
            break
    return direct, hit, logs

def _probe_parse(ps, page, start):
    """串行短路版（PARSE_PROBE_ALL=False 时用）：命中即停。"""
    n = len(ps)
    log = []
    for k in range(n):
        i = (start + k) % n
        _i, _n, direct, status = _probe_one(i, ps[i][0], ps[i][1], page)
        log.append(status)
        if direct:
            return direct, i, log
    return "", -1, log

def _parse_start(ps):
    """起点：PARSE_INDEX>=0 锁定该条；<0 时取轮换游标。"""
    try:
        fixed = int(PARSE_INDEX)
    except Exception:
        fixed = -1
    n = len(ps)
    if fixed >= 0:
        return max(0, min(fixed, n - 1)), True
    try:
        c = int(_G["parse_cursor"]) % n
    except Exception:
        c = 0
    return c, False

def _remember_parse(page, idx):
    _G["parse_last"][page] = idx
    if len(_G["parse_last"]) > 64:
        _G["parse_last"].clear()

def _is_official(page):
    return bool(_OFFICIAL_PAGE.search(_host(page)))

_OFFICIAL_FLAGS = [
    (re.compile(r'qq\.com$', re.I), "qq"),
    (re.compile(r'iqiyi\.com$', re.I), "iqiyi"),
    (re.compile(r'youku\.com$', re.I), "youku"),
    (re.compile(r'mgtv\.com$', re.I), "mgtv"),
    (re.compile(r'pptv\.com$', re.I), "pptv"),
    (re.compile(r'sohu\.com$', re.I), "sohu"),
    (re.compile(r'(?:migu|miguvideo)\.com$', re.I), "migu"),
]

def _official_flag(page):
    h = _host(page)
    for rx, fl in _OFFICIAL_FLAGS:
        if rx.search(h):
            return fl
    return ""

def _official_urls(text, base=""):
    """★ 从任意文本抠出「真实官方播放页」，覆盖 <a>/iframe/JS/?url=/转义。

    返回按可信度排序的去重列表：带 vid/mid/cover/id= 的排最前。
    98 中转页里如果没有 <a href>，靠这个函数仍能拿到 v.qq.com 地址。
    """
    raw = _unesc(str(text or ""))
    try:
        dec = urllib.parse.unquote(raw)
        if dec != raw:
            raw += "\n" + dec
    except Exception:
        pass
    out, seen = [], set()
    for m in _OFFICIAL_URL_RE.finditer(raw):
        u = _abs(m.group(0).rstrip(".,;:)\"'\u3002"), base)
        if not u or not _is_official(u) or u in seen:
            continue
        seen.add(u)
        out.append(u)
    def score(u):
        q = urllib.parse.urlsplit(u)
        blob = (q.path + "?" + q.query).lower()
        s = 0
        for k in ("cover", "/vid", "vid=", "mid=", "/v_", "id=", "cid=",
                  "kbsweb", "game.htm", "/x/", "page"):
            if k in blob:
                s += 2
        if len(q.path.rstrip("/")) < 4:
            s -= 3
        return -s
    return sorted(out, key=score)

def _resolve_official(target, headers):
    """★★ 把「官方线路」还原成真实官方页再交壳（v7.5 核心修正）。

    用户点的是腾讯国语/腾讯原声，但 98 详情页给的常是本站中转页：
      · <a href> 只是壳，真实页在 iframe src / JS / ?url= 里
      · 或直接 302 到官方页
    只抓 <a> 时抽不到 → 把 98 中转页交壳 → 壳不认域名 → 「播放地址解析失败」。
    这里依次尝试：target 自身 → query 内嵌 → fetch 后 final url → 整页 HTML。
    全程把链路写进 _G['official_trace']，留内存备查。
    """
    tr = _G.setdefault("official_trace", [])
    tr.clear()
    tr.append("原始 target: " + str(target)[:160])
    hd = dict(headers or {})

    cands = _official_urls(target, SITE + "/")
    tr.append("target/query 内抠到官方页: %d 条" % len(cands))

    if not cands and _is98(target):
        try:
            h, final = _fetch(target, ref=SITE + "/", timeout=4)
            tr.append("中转页 fetch: %s / final: %s" %
                      ("成功 %d 字" % len(h) if h else "无内容",
                       str(final)[:120] or "无"))
            if final and _is_official(final):
                cands.append(final)
                tr.append("final(302) 命中官方页")
            if h:
                found = _official_urls(h + "\n" + str(final or ""), final or target)
                tr.append("整页 HTML 抠到官方页: %d 条" % len(found))
                for u in found:
                    if u not in cands:
                        cands.append(u)
        except Exception as e:
            tr.append("中转页 fetch 异常: " + str(e)[:70])

    if cands:
        real = cands[0]
        tr.append("★ 最终交壳: " + real[:160])
        for i, u in enumerate(cands[1:4]):
            tr.append("   备选[%d]: %s" % (i + 1, u[:140]))
        _G["parse_used"] = "官方线路→还原真实官方页→壳解析"
        return _official_to_shell(real, hd)

    tr.append("⚠ 未抠到官方页，交壳的是中转页 —— 壳很可能报解析失败")
    tr.append("   请把以上几行发给作者，用于补一条中转页规则")
    _G["parse_used"] = "官方线路→未抠到真实官方页(交中转页)"
    return _clean_shell(target, hd)

def _page_url(u, n):
    """DedeCMS 数字分页：list_208_1.html → list_208_<n>.html。"""
    if not u:
        return ""
    mm = re.search(r"(list_\d+_)(\d+)(\.html?)$", u, re.I)
    if mm:
        return u[:mm.start()] + mm.group(1) + str(n) + mm.group(3)
    return ""

def _next_page(html, base):
    """从分类页里找「下一页」链接（兼容 » / 下页 / 末页）。"""
    for href, text in _links(html or "", base or ""):
        if _text(text) in ("下一页", "下页", "»", "末页", ">"):
            return href
    return ""

def _max_page(html, base):
    """★ 从分类页里读真实总页数：数字页码链接 + list_N_<n>.html + 「共N页」。
    旧版只靠「有没有下一页」猜，pagecount 恒为 2，壳翻两页就停，
    足球录像自然比原站少一大截。"""
    mx = 1
    for href, inner in _links(html or "", base or ""):
        mm = re.search(r'list_\d+_(\d+)\.html?', href, re.I)
        if mm:
            try:
                mx = max(mx, int(mm.group(1)))
            except Exception:
                pass
        t = _text(inner).strip()
        if t.isdigit() and 1 <= int(t) <= 99:
            mx = max(mx, int(t))
    mm = re.search(r'(?:共|总)\s*(\d{1,3})\s*页', html or "")
    if mm:
        try:
            mx = max(mx, int(mm.group(1)))
        except Exception:
            pass
    return min(mx, 30)

def _canon_cat_url(u, html, base):
    """★ 把分类 URL 规范成 list_N_1.html，让 _page_url 能直接算第 n 页。
    目录首页（/zqlx/）没有数字页码时翻页只能靠「下一页」链逐跳，很慢。"""
    for href, _t in _links(html or "", base or ""):
        if _is98(href) and re.search(r'list_\d+_1\.html?$', href, re.I):
            return href
    m = re.search(r'https?://[^\s"\'<>]+/list_\d+_1\.html?', html or "", re.I)
    if m:
        return _abs(m.group(0), base)
    return u

def _recent_ok(title, now=None):
    """★ 标题里的日期是否落在「近 NBA_RECENT_DAYS 天（含当天）」。

    支持：11月20日 / 2026年11月20日 / 11/20 / 2026/11/20。
    年份缺省时试 去年/今年/明年，跨年跨月都能对上（12月31日 vs 1月1日）。
    不认 112-108 这类比分（中文月日或斜杠格式才认）。
    没解析出日期 → 由 NBA_RECENT_KEEP_NODATE 决定。
    """
    d0 = now or _TODAY_OVERRIDE or date.today()
    lo = d0 - timedelta(days=max(NBA_RECENT_DAYS, 1) - 1)
    s = str(title or "")
    cand = []
    for m in re.finditer(r'(20\d{2})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日', s):
        cand.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r'(?<!\d)(\d{1,2})\s*月\s*(\d{1,2})\s*日', s):
        mo, dd = int(m.group(1)), int(m.group(2))
        for yy in (d0.year - 1, d0.year, d0.year + 1):
            cand.append((yy, mo, dd))
    for m in re.finditer(r'(?<!\d)(20\d{2})/(\d{1,2})/(\d{1,2})(?!\d)', s):
        cand.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r'(?<!\d)(20\d{2})-(\d{1,2})-(\d{1,2})(?!\d)', s):
        cand.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r'(?<!\d)(\d{1,2})/(\d{1,2})(?!\d)', s):
        mo, dd = int(m.group(1)), int(m.group(2))
        for yy in (d0.year - 1, d0.year, d0.year + 1):
            cand.append((yy, mo, dd))
    if not cand:
        return bool(NBA_RECENT_KEEP_NODATE)
    for yy, mo, dd in cand:
        try:
            d = date(yy, mo, dd)
        except Exception:
            continue
        if lo <= d <= d0:
            return True
    return False

OLD_SORT_ON = True
OLD_SORT_AFTER_DAYS = 3
_DROP_GROUP = re.compile(r'CCTV|央视|cntv', re.I)
OLD_SORT_ORDER = ["腾讯国语", "腾讯原声", "国语回放"]
NEAR_SORT_ORDER = ["国语回放", "腾讯国语", "腾讯原声"]

def _reorder_groups(items, names):
    """稳定地把 names 里的分组按序提到前面；名单外保持原相对顺序。"""
    n = len(names)

    def key(g):
        s = str(g or "")
        for i, kw in enumerate(names):
            if kw in s:
                return i
        return n
    return sorted(list(items), key=lambda kv: key(kv[0]))

def _game_days(title, now=None):
    """比赛距今天的天数；解析不出日期返回 None（保守不改排序）。

    与 _recent_ok 用同一套日期格式（中文月日 / 带年份 / 斜杠 / 横线），
    缺年份时试 去年/今年/明年，跨年跨月都能对上。
    ★ 已有带年份的完整日期时，不再用「11月20日」这类无年份正则二次解析：
      否则「2026年11月30日」会被补出一个「2025年11月30日」候选(359天前)，
      把未来的比赛误判成老比赛。
    ★ 未来日期一律跳过，不会被当成老比赛。
    """
    d0 = now or _TODAY_OVERRIDE or date.today()
    s = str(title or "")
    cand = []
    has_year = False
    for m in re.finditer(r'(20\d{2})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日', s):
        has_year = True
        cand.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r'(?<!\d)(20\d{2})/(\d{1,2})/(\d{1,2})(?!\d)', s):
        has_year = True
        cand.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    for m in re.finditer(r'(?<!\d)(20\d{2})-(\d{1,2})-(\d{1,2})(?!\d)', s):
        has_year = True
        cand.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    if not has_year:
        for m in re.finditer(r'(?<!\d)(\d{1,2})\s*月\s*(\d{1,2})\s*日', s):
            mo, dd = int(m.group(1)), int(m.group(2))
            for yy in (d0.year - 1, d0.year, d0.year + 1):
                cand.append((yy, mo, dd))
        for m in re.finditer(r'(?<!\d)(\d{1,2})/(\d{1,2})(?!\d)', s):
            mo, dd = int(m.group(1)), int(m.group(2))
            for yy in (d0.year - 1, d0.year, d0.year + 1):
                cand.append((yy, mo, dd))
    if not cand:
        return None
    best = None
    for yy, mo, dd in cand:
        try:
            d = date(yy, mo, dd)
        except ValueError:
            continue
        delta = (d0 - d).days
        if delta < 0:                 # 未来日期不误判成老比赛
            continue
        if best is None or delta < best:
            best = delta
    return best

def _old_group_rank(g):
    """老比赛的分组排序键；不在指定名单里的分组一律排在最后。"""
    s = str(g or "")
    for i, kw in enumerate(OLD_SORT_ORDER):
        if kw in s:
            return i
    return len(OLD_SORT_ORDER)

def _clean_shell(page, hd, prefix=""):
    """★★ 极简交壳返回：只留标准三件套，绝不写 msg。
    壳会把 playerContent 的 msg 当「播放失败原因」弹出 ⚠ 页并中断解析，
    这就是截图里「已交 OK影视 壳子解析」那行字的来源。"""
    out = {"parse": 1, "url": page, "header": hd}
    if prefix:
        out = {"parse": 0, "url": prefix + page, "header": hd}

    if not prefix and _is_official(page):
        if OFFICIAL_ADD_FLAG:
            fl = _official_flag(page)
            if fl:
                out["flag"] = fl
        if OFFICIAL_JX:
            out["jx"] = 1

    if not OFFICIAL_CLEAN:
        out.update({"playUrl": "", "format": "",
                    "msg": "已交 OK影视 壳子解析"})
    return out

def _https_parses(ps):
    """只留能拼播放页的 https 解析（兼容回退模式用）。"""
    out = []
    for name, u in ps:
        s = str(u or "").strip()
        low = s.lower()
        if not low.startswith("https://"):
            continue
        if "url=" not in low and "{url}" not in s:
            continue
        out.append((name, s))
    return out

def _official_to_shell(page, headers):
    """★★ 官方页 v7.5：拿到真实官方页后 py 零动作，原样极简交壳。

    壳自己已配好「先超级解析 → 失败自动走 https 解析」的内部解析链，
    不需要 py 回调、不需要 py 抢先探测、不需要再点一下。
    官方页不能直连，所以连 _stream_ok / 取流都不做（判定放在最前）。
    """
    hd = dict(headers or {})
    hd["User-Agent"] = _UA
    hd["Referer"] = page
    prefix = str(OFFICIAL_SNIFF_PREFIX or "").strip()

    _G["shell_turn"].pop(page, None)
    _G["official_turn"].pop(page, None)
    _G["parse_probe_log"] = []
    _G["parse_dead"] = False

    if prefix:
        _G["parse_used"] = "官方页→X5嗅探(备选)"
        return _clean_shell(page, hd, prefix)

    if OFFICIAL_AUTO_HTTPS:
        try:
            ps, _note = _get_parses()
            cand = _https_parses(ps) if OFFICIAL_HTTPS_ONLY else list(ps or [])
            if cand:
                start, _fixed = _parse_start(cand)
                _G["parse_round"] = int(_G.get("parse_round") or 0) + 1
                if PARSE_PROBE_ALL:
                    direct, hit, logs = _probe_parse_all(cand, page, start)
                else:
                    direct, hit, logs = _probe_parse(cand, page, start)
                _G["parse_probe_log"] = logs
                if direct:
                    _G["parse_used"] = "官方页→https解析直链(兼容模式)"
                    return {"parse": 0, "url": direct, "header": hd,
                            "format": "video/mp4"}
        except Exception:
            _G["parse_probe_log"] = []

    _G["parse_used"] = "官方页→壳超级解析(顺序由壳：超级解析→https)"
    return _clean_shell(page, hd)

def _shell_return(page, head_note, headers, why):
    """非官方页交壳：同样必须零 msg，否则壳会弹 ⚠ 页中断解析。"""
    hd = dict(headers or {})
    prefix = str(OFFICIAL_SNIFF_PREFIX or "").strip()
    if prefix and _is_official(page):
        hd["User-Agent"] = _UA
        hd["Referer"] = page
        _G["parse_used"] = "壳嗅探(video://前缀)"
    return _clean_shell(page, hd, prefix if prefix and _is_official(page) else "")

def _fallback_parse(page, head_note, headers):
    """★★ v6.9 默认顺序（按用户要求）：
      ① py 直取 1080P（在本函数之外，优先级最高）
      ② 取不到 → 一律【先交 OK影视 壳子自带解析】(parse=1 + jx=1)
      ③ 壳解析播不了、返回再点同一集 → 订阅 ext.parses 全量并行尝试，
         命中直链 parse=0；没命中/全超时 → 又回 ②（壳→parses→壳 循环）

    ⚠ playerContent 一次性返回，parse=1 交出去后 py 本轮即结束，没有
      「壳失败回调 py」的机制，所以 ②③ 只能靠「同一集重试」实现。
    """
    _G["parse_used"] = ""
    _G["parse_probe_log"] = []
    if SHELL_FIRST and SHELL_PARSE_FALLBACK:
        turn = int(_G["shell_turn"].get(page, 0) or 0)
        if turn == 0 or not PARSE_ON_RETRY:
            _G["shell_turn"][page] = 1 if PARSE_ON_RETRY else 0
            _G["parse_dead"] = False
            _G["parse_used"] = "壳子内置解析(默认·优先)"
            return _shell_return(
                page, head_note, headers,
                "已交 OK影视 壳子自带解析。若播不了，返回再点同一集，"
                "会改试订阅 ext.parses 全量")
        _G["shell_turn"][page] = 0
        _G["parse_used"] = "重试升级：订阅parses全量尝试"
        head_note += "（壳解析未成功·本轮改试订阅parses）"
    ps, note = _get_parses()
    if ps:
        n = len(ps)
        start, fixed = _parse_start(ps)
        probe_log = []

        if PARSE_PROBE:
            _G["parse_round"] = int(_G.get("parse_round") or 0) + 1
            if PARSE_PROBE_ALL:
                direct, hit, probe_log = _probe_parse_all(ps, page, start)
                how = "全部尝试 %d 条" % n
            else:
                direct, hit, probe_log = _probe_parse(ps, page, start)
                how = "逐个尝试(命中即停)"
            _G["parse_probe_log"] = probe_log
            if direct:
                _G["parse_dead"] = False
                _G["shell_turn"].pop(page, None)   # 已能直连，重置为先壳
                _remember_parse(page, hit)
                _G["parse_used"] = "[%d]%s 探测直链(第%d轮)" % (
                    hit, ps[hit][0], _G["parse_round"])
                return {"parse": 0, "playUrl": "", "url": direct, "jx": 0,
                        "header": headers, "format": "video/mp4",
                        "msg": (head_note + " → %s，起点[%d]，命中 [%d/%d] %s。"
                                "逐条：%s"
                                % (how, start, hit, n, ps[hit][0],
                                   "；".join(probe_log[:8])))}

            dead = bool(probe_log) and all(
                ("超时/不可达" in x or "地址无效" in x or "未执行" in x)
                for x in probe_log)
            _G["parse_dead"] = dead
            if dead:
                _G["parse_used"] = "全部解析不可达"
                tip = (head_note + " → 订阅里的 %d 条解析接口暂时不可达，"
                       "已默认交 OK影视 壳子解析。逐条：%s"
                       % (n, "；".join(probe_log[:8])))
                if PARSE_DEAD_USE_SHELL and SHELL_PARSE_FALLBACK:
                    return _shell_return(page, head_note, headers, tip)
                return {"parse": 0, "playUrl": "",
                        "url": "【解析接口全部不可达】请改选第一组【国语回放】，"
                               "或在订阅 ext.parses 换成可用的 https 解析。",
                        "header": headers, "format": "", "msg": tip}
        else:
            _G["parse_dead"] = False

        if not PARSE_ADDR_FALLBACK:
            _G["parse_used"] = "壳子内置解析(默认)"
        else:
            idx = start
            if not fixed and n > 1:
                last = _G["parse_last"].get(page)
                if last is not None and idx == last:
                    idx = (idx + 1) % n  # 同一播放页重试跳过上次那条
            name, base = ps[idx]
            joined = _parse_join(base, page)
            if joined:
                if not fixed:
                    _G["parse_cursor"] = (idx + 1) % n
                _remember_parse(page, idx)
                _G["parse_used"] = "[%d]%s 解析地址" % (idx, name)
                others = "、".join("%d:%s" % (i, nm)
                                  for i, (nm, _u) in enumerate(ps[:6]))
                sn = 1 if PARSE_AS_SNIFF else 0
                tail = ("；探测：" + "；".join(probe_log[-3:])) if probe_log else ""
                return {"parse": sn, "playUrl": "", "url": joined, "jx": sn,
                        "header": headers, "format": "",
                        "msg": (head_note + " → parses 兜底 [%d/%d] %s（自动轮换，"
                                "重试会换下一条）。候选：%s。%s"
                                % (idx, n, name, others, tail))}

    if SHELL_PARSE_FALLBACK:
        if "默认" not in _G["parse_used"]:
            _G["parse_used"] = "壳子内置解析(默认)"
        return _shell_return(
            page, head_note, headers,
            "已默认交 OK影视 壳子内置解析。订阅 parses 没吐直链/"
            "全不可达/没配置都会走这里。想回到文字提示，把 "
            "SHELL_PARSE_FALLBACK 改 False")
    return {"parse": 0, "playUrl": "", "url": ("【未取到直链】" + head_note +
            "。py 不内置解析：请在订阅里给本源加 ext.parses，"
            "或把 SHELL_PARSE_FALLBACK 改成 True。"),
            "header": headers, "format": ""}

_B62 = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def _bid_to_mid(bid):
    try:
        out = ""
        for i in range(len(bid) - 4, -4, -4):
            seg = bid[max(i, 0):i + 4]
            v = 0
            for ch in seg:
                v = v * 62 + _B62.index(ch)
            out = (str(v).zfill(7) if i > 0 else str(v)) + out
        return out
    except Exception:
        return ""

def _weibo_ids(url):
    p = urllib.parse.urlsplit(url)
    bid = (p.path.rstrip("/").split("/")[-1] or "").replace(".html", "")
    m = re.search(r"1034[:/](\w{6,48})", url)
    if m:
        o = m.group(1)
        return (o if o.isdigit() else _bid_to_mid(o)), bid
    if bid.isdigit() and len(bid) >= 10:
        return bid, bid
    return _bid_to_mid(bid), bid

def _wb_req(url, data=None, ref="https://weibo.com/", ajax=False, timeout=4):
    h = {"User-Agent": _WB_UA, "Accept-Language": "zh-CN,zh;q=0.9",
         "Accept": ("application/json, text/plain, */*" if ajax
                    else "text/html,application/xhtml+xml,*/*;q=0.8"),
         "Referer": ref}
    if ajax:
        h["X-Requested-With"] = "XMLHttpRequest"
    if data is not None:
        h["Origin"] = "https://weibo.com"
        h["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
    ck = WB_COOKIE or _G["wb_visitor"]
    if ck:
        h["Cookie"] = ck
        if ajax:
            mx = re.search(r"(?:^|;\s*)XSRF-TOKEN=([^;]+)", ck)
            if mx:
                h["X-XSRF-TOKEN"] = urllib.parse.unquote(mx.group(1))
    try:
        body = data.encode("utf-8") if isinstance(data, str) else data
        req = urllib.request.Request(url, data=body, headers=h)
        op = urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            urllib.request.HTTPSHandler(context=_ctx))
        with op.open(req, timeout=timeout) as r:
            _wb_learn(r.headers)
            raw = r.read()
            if (r.headers.get("Content-Encoding") or "").lower() == "gzip":
                raw = gzip.decompress(raw)
            return raw.decode("utf-8", "ignore")
    except Exception:
        return ""

_WB_MEDIA_HEADERS = {
    "User-Agent": _WB_UA,
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "https://weibo.com/",
    "Origin": "https://weibo.com",
    "sec-ch-ua": '"Chromium";v="124", "Android WebView";v="124", "Not-A.Brand";v="99"',
    "sec-ch-ua-mobile": "?1",
    "sec-ch-ua-platform": '"Android"',
    "Sec-Fetch-Dest": "video",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-site",
}

def _wb_media_bytes(url, rng=""):
    """取直链字节；返回 (code, ctype, body, content_range)。"""
    if not url or not str(url).startswith("http"):
        return 200, "video/MP2T", b"", ""
    hd = dict(_WB_MEDIA_HEADERS)
    if rng:
        hd["Range"] = str(rng)
    try:
        req = urllib.request.Request(url, headers=hd)
        op = urllib.request.build_opener(
            urllib.request.ProxyHandler({}),
            urllib.request.HTTPSHandler(context=_ctx))
        with op.open(req, timeout=8) as r:
            body = r.read()
            return (r.status or 200,
                    r.headers.get("Content-Type") or "video/mp4",
                    body, r.headers.get("Content-Range") or "")
    except urllib.error.HTTPError as e:
        try:
            return e.code, "video/mp4", e.read(), ""
        except Exception:
            return e.code, "video/mp4", b"", ""
    except Exception:
        return 200, "video/MP2T", b"", ""

def _wb_set_visitor(ck):
    _G["wb_visitor"] = ck
    try:
        import time as _t
        _G["wb_visitor_ts"] = _t.time() if ck else 0.0
    except Exception:
        _G["wb_visitor_ts"] = 0.0

def _wb_learn(headers):
    try:
        vals = headers.get_all("Set-Cookie") or []
        sub = subp = ""
        for v in vals:
            m = re.search(r"(?:^|;\s*)SUB=([^;]+)", v)
            if m and len(m.group(1)) >= 20:
                sub = m.group(1)
            m = re.search(r"(?:^|;\s*)SUBP=([^;]+)", v)
            if m:
                subp = m.group(1)
        if not sub:
            return
        old = re.search(r"SUB=([^;]+)", _G["wb_visitor"] or "")
        if old and old.group(1) == sub:
            _wb_set_visitor(_G["wb_visitor"])
            return
        _wb_set_visitor("SUB=" + sub + ("; SUBP=" + subp if subp else ""))
    except Exception:
        pass

def _wb_guest_handshake():
    _before = _G["wb_visitor"]
    _ts0 = _G["wb_visitor_ts"]
    try:
        b0 = _wb_req("https://passport.weibo.com/visitor/genvisitor2",
                     data=("cb=visitor_gray_callback&ver=20250916&tid="
                           "&from=weibo&webdriver=false"
                           "&return_url=https%3A%2F%2Fweibo.com%2F"),
                     ref="https://weibo.com/", timeout=3)
        sub = re.search(r'"sub"\s*:\s*"([^"]+)"', b0 or "")
        subp = re.search(r'"subp"\s*:\s*"([^"]+)"', b0 or "")
        if sub and len(sub.group(1)) >= 20:
            ck = "SUB=" + sub.group(1)
            if subp:
                ck += "; SUBP=" + subp.group(1)
            _wb_set_visitor(ck)
            return True
    except Exception:
        pass
    try:
        fp = urllib.parse.quote(json.dumps(
            {"os": "1", "browser": "Chrome124,0,0,0", "fonts": "undefined",
             "screenInfo": "1920*1080*24", "plugins": ""}, separators=(",", ":")))
        b1 = _wb_req("https://passport.weibo.com/visitor/genvisitor"
                     "?cb=gen_callback&fp=" + fp + "&from=weibo",
                     ref="https://passport.weibo.com/visitor/visitor", timeout=3)
        mt = re.search(r'"tid"\s*:\s*"([^"]+)"', b1 or "")
        if mt:
            b2 = _wb_req("https://passport.weibo.com/visitor/visitor?a=incarnate&t="
                         + urllib.parse.quote(mt.group(1), safe="")
                         + "&w=3&c=095&cb=restore_back&from=weibo",
                         ref="https://passport.weibo.com/visitor/visitor", timeout=3)
            sub = re.search(r'"sub"\s*:\s*"([^"]+)"', b2 or "")
            subp = re.search(r'"subp"\s*:\s*"([^"]+)"', b2 or "")
            if sub:
                ck = "SUB=" + sub.group(1)
                if subp:
                    ck += "; SUBP=" + subp.group(1)
                _wb_set_visitor(ck)
                return True
    except Exception:
        pass
    try:
        _wb_req("https://weibo.com/", ref="https://weibo.com/", timeout=3)
    except Exception:
        pass
    return bool(_G["wb_visitor"] and
                (_G["wb_visitor"] != _before or _G["wb_visitor_ts"] != _ts0))

def _wb_visitor():
    if WB_COOKIE:
        return
    try:
        import time as _t
        now = _t.time()
    except Exception:
        now = 0
    if _G["wb_visitor"] and now - (_G["wb_visitor_ts"] or 0) < _WB_VISITOR_TTL:
        return
    if _wb_guest_handshake():
        return
    if not _G["wb_visitor"]:
        _wb_set_visitor(_WB_GUEST_SEED)

def _qscore(label, key, url):
    t = (str(label) + " " + str(key) + " " + str(url)).lower()
    if "1080" in t:
        return 100
    if "4k" in t or "2160" in t:
        return 98
    if "720" in t or "hd" in t:
        return 90
    if "480" in t or "360" in t or "sd" in t:
        return 40
    return 70

def _stream_ok(v):
    v = (v or "").strip()
    return (len(v) > 12 and (v.startswith("http") or v.startswith("//"))
            and re.search(r"\.(?:mp4|m3u8|flv|m4v)(?:\?|$)", v, re.I))

def _json_streams(node, ctx="", out=None):
    if out is None:
        out = []
    if len(out) > 40:
        return out
    if isinstance(node, dict):
        local = ctx
        for k, v in node.items():
            if isinstance(v, str) and str(k).lower() in (
                    "quality_label", "quality_desc", "label", "definition",
                    "name", "mime") and len(v) < 40:
                local = (local + " " + v).strip()
        for k, v in node.items():
            kl = str(k)
            tag = kl if re.search(r"1080|720|480|hd|sd|mp4|quality|label",
                                  kl, re.I) else local
            if isinstance(v, str) and _stream_ok(v):
                out.append((_qscore(tag, kl, v), tag, _abs(_unesc(v))))
            elif isinstance(v, (dict, list)):
                _json_streams(v, tag or local, out)
    elif isinstance(node, list):
        for x in node:
            _json_streams(x, ctx, out)
    return out

def _weibo_pick(body):
    """从响应挑最高清晰度。只解析 3 个 JSON 起点，杜绝大 HTML 逐字符扫描。"""
    s = _unesc(body or "")
    out = []
    dec = json.JSONDecoder()
    starts = []
    st = s.lstrip()
    if st[:1] in ("{", "["):
        starts.append(len(s) - len(st))
    for kw in ("playback_list", "Component_Play_Playinfo", "media_info"):
        i = s.find('"' + kw + '"')
        if i >= 0:
            j = s.rfind("{", max(0, i - 300), i)
            if j >= 0:
                starts.append(j)
    for i in starts[:3]:
        try:
            obj, end = dec.raw_decode(s, i)
            if end > i + 40:
                out += _json_streams(obj)
        except Exception:
            pass
    for key in ("stream_url_hd", "mp4_hd_url", "mp4_1080p_url",
                "stream_url", "mp4_sd_url"):
        for m in re.finditer(r'"%s"\s*:\s*"([^"]{8,900})"' % key, s, re.I):
            u = _abs(_unesc(m.group(1)))
            if u:
                out.append((_qscore(key, key, u), key, u))
    for m in _MEDIA_RE.finditer(s):
        out.append((_qscore("", "", m.group(0)), "", m.group(0)))
    seen, res = set(), []
    for sc, lab, u in sorted(out, key=lambda x: -x[0]):
        if u and u not in seen:
            seen.add(u)
            res.append((sc, lab, u))
    return res

def _wb_reauth():
    """★ 真自愈：撞到登录墙时清空会话，重跑全部自动通道（含被动学习）。
    60 秒节流防风暴；只有拿到不同的 SUB 才值得完整重试一次。"""
    import time as _t
    _now = _t.time()
    if _now - getattr(_wb_reauth, "_last", 0.0) < 60:
        return False
    _wb_reauth._last = _now
    _old = _G["wb_visitor"]
    _G["wb_visitor"] = ""
    _G["wb_visitor_ts"] = 0.0
    try:
        _wb_visitor()
    except Exception:
        pass
    _o = re.search(r"SUB=([^;]+)", _old or "")
    _n = re.search(r"SUB=([^;]+)", _G["wb_visitor"] or "")
    return bool(_n and (not _o or _n.group(1) != _o.group(1)))

def _weibo_resolve(url, _retry=0):
    """返回 (最优直链, 清晰度分)。日志写 _G['wb_log'] 留内存备查。"""
    log = _G["wb_log"]
    log[:] = []
    mid, bid = _weibo_ids(url)
    log.append("bid=%s mid=%s" % (bid, mid or "?"))
    if WB_COOKIE:
        log.append("Cookie: 文件顶部 WB_COOKIE 已填")
    elif _G["wb_visitor"]:
        _wb_visitor()
        log.append("Cookie: 已缓存游客会话")
    else:
        _wb_visitor()
        log.append("游客会话: " + ("OK" if _G["wb_visitor"]
                                  else "失败 → 请填 WB_COOKIE"))

    page = _wb_req(url, ref="https://weibo.com/", timeout=4)
    oids = []
    if page:
        for m in re.finditer(r"1034[:/]([A-Za-z0-9]{8,48})", _unesc(page)):
            o = "1034:" + m.group(1)
            if o not in oids:
                oids.append(o)
        log.append("正文页 len=%d oid=%s" % (len(page),
                   ",".join(oids[:2]) or "无"))
    if mid and ("1034:" + mid) not in oids:
        oids.append("1034:" + mid)

    aj = lambda i: ("https://weibo.com/ajax/statuses/show?id=" + i +
                    "&locale=zh-CN&isGetLongText=true")
    sources = []
    if mid:
        sources.append(("ajax/mid", "GET", aj(mid), "", ""))
    if bid and bid != mid:
        sources.append(("ajax/bid", "GET", aj(bid), "", ""))
    if oids:
        oid = oids[0]
        pg = "/tv/show/" + oid
        payload = urllib.parse.urlencode({
            "data": json.dumps({"Component_Play_Playinfo": {"oid": oid}},
                               separators=(",", ":")), "page": pg})
        sources.append(("tv/component", "POST",
                        "https://weibo.com/tv/api/component?page=" +
                        urllib.parse.quote(pg, safe="/:"),
                        payload, "https://weibo.com" + pg))
    if mid:
        sources.append(("m/statuses", "GET",
                        "https://m.weibo.cn/statuses/show?id=" + mid, "", ""))
    sources.append(("pc正文页", "GET", url, "", ""))

    best, sc, auth_fail = "", 0, False
    for name, kind, arg, payload, ref in sources:
        if auth_fail and "m.weibo.cn" not in arg:
            continue
        try:
            if kind == "POST":
                body = _wb_req(arg, data=payload, ref=ref, ajax=True)
            elif arg == url and page:
                body = page
            else:
                body = _wb_req(arg, ref=("https://m.weibo.cn/"
                                         if "m.weibo.cn" in arg
                                         else "https://weibo.com/"),
                               ajax=name.startswith("ajax/"), timeout=3)
            if not body:
                log.append("%-13s 无响应" % name)
                continue
            if re.search(r'"ok"\s*:\s*-?100|login\.php|visitor/visitor',
                         body[:400], re.I):
                log.append("%-13s 需登录(缺Cookie)" % name)
                auth_fail = True
                continue
            c = _weibo_pick(body)
            log.append("%-13s len=%-6d 流=%d 最佳=%s" %
                       (name, len(body), len(c),
                        (c[0][1] or c[0][2][:40]) if c else "无"))
            if c and c[0][0] > sc:
                best, sc = c[0][2], c[0][0]
            if sc >= 100:
                break
        except Exception as e:
            log.append("%-13s 异常 %s" % (name, str(e)[:40]))
    if not best:
        if auth_fail and _retry < 1 and _wb_reauth():
            _snap = list(log) + ["自愈: 游客会话已重建，重试取流一次"]
            _r = _weibo_resolve(url, _retry + 1)
            log[:0] = _snap + ["--- 自愈后重试 ---"]
            return _r
        if auth_fail:
            log.append("自愈: 握手端点不通或会话未变化，跳过重试")
        log.append("结论: 未取到直链，请填 WB_COOKIE 后重启")
    return best, sc

class Spider(Spider):

    VERSION = "98直播吧 v9.0（精简稳定版）"

    def getName(self):
        return "98直播吧"

    def init(self, extend=""):
        _start_warm(self)   # ★ 壳启动即异步预热推荐（后台线程，主线程零网络）
        try:
            if not extend:
                return
            if isinstance(extend, dict):
                obj = extend
            else:
                s = str(extend).strip()
                try:
                    obj = json.loads(s)
                except Exception:
                    obj = s          # 整段文本交给 _collect_from_text 处理
            if isinstance(obj, str):
                one = []
                _collect_from_text(obj, one)
                if one:
                    _G["cfg_parses"] = one
            elif isinstance(obj, (dict, list)):
                one = []
                _collect_parses(obj, one)
                if isinstance(obj, dict):
                    for k in ("config", "data", "text", "content"):
                        v = obj.get(k)
                        if isinstance(v, str) and len(v) > 60:
                            _collect_from_text(v, one)
                if isinstance(obj, dict):
                    subs, local_files = [], []
                    for k in ("subscribe", "subscribeUrl", "sub", "url",
                              "parses_file", "parsesFile", "configFile",
                              "config_file", "file", "path"):
                        v = str(obj.get(k) or "").strip()
                        if not v:
                            continue
                        u = _maybe_sub_url(v)
                        if u:
                            subs.append(u)
                            continue
                        low = v.lower()
                        if not low.startswith(("http://", "https://")) and \
                                (low.startswith("/") or "\\" in v or
                                 low.endswith((".json", ".txt", ".js"))):
                            local_files.append(v)
                    if local_files:
                        _G["cfg_files"] = local_files[:6]
                    arr = obj.get("urls")
                    if isinstance(arr, list):
                        for it in arr[:12]:
                            if isinstance(it, dict):
                                it = it.get("url") or ""
                            u = _maybe_sub_url(str(it or ""))
                            if u:
                                subs.append(u)
                    if subs:
                        _G["ext_subs"] = subs
                if one:
                    _G["cfg_parses"] = one
            _G["parses"] = None       # 让下次兜底重新汇总（含订阅 URL）
        except Exception:
            pass

    def destroy(self):
        pass

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    config = {
        "player": {},
        "filter": {}   # 直播分类已隐藏，不再挂它的筛选组
    }
    header = {
        "User-Agent": _UA,
        "Referer": SITE + "/"
    }

    def homeContent(self, filter):
        """★ 纯静态、零网络；一级分类只输出 SHOW_CATS 白名单里的。"""
        _start_warm(self)   # 双保险：壳必调本方法，保证预热一定启动（幂等）
        result = {}
        classes = []
        for k, n, _p in _VISIBLE_CATS:
            classes.append({'type_name': n, 'type_id': k})
        result['class'] = classes
        if filter and self.config['filter']:
            result['filters'] = self.config['filter']
        return result

    def homeVideoContent(self):
        """★ 壳子预览页「更新推荐」与【NBA录像】分类栏下显示完全一致。

        直接复用 categoryContent("nba", 1) 的最终列表：近三天、国语回放
        校验、排除集锦/精华/十佳、顺序、备注全部一致，不会再混入腾讯
        原声/国语卡片。

        ★★ 分类更新 → 首页跟着更新：分类页每次成功刷新都会覆盖
        _G["nba_final"] 并把 nba_rev +1。本方法【每次都以 nba_final 为
        唯一真相】，不用自己那份旧快照短路返回，所以点一次分类刷新，
        再回首页就是新列表；同步版本号记在 home_rev。
        读缓存是纯内存、零网络请求，不会拖慢首页。
        ★ 冷启动：后台线程预热，主线程最多等 HOME_WARM_WAIT 秒即出推荐；
          断网/分类失败不清空已有结果。
        """
        if not HOME_SHOW_NBA:
            return {'list': []}
        items = []
        try:
            if HOME_NBA_SYNC_CAT:
                final = _G.get("nba_final")
                if final is None:
                    if HOME_WARM_ON:
                        _start_warm(self)
                        if HOME_WARM_WAIT > 0:
                            try:
                                _WARM_EVT.wait(HOME_WARM_WAIT)
                            except Exception:
                                pass
                        final = _G.get("nba_final")
                        if final is not None:
                            items = list(final)      # 后台已算完：最终一致结果
                        else:
                            _pg = _G.get("nba_page")
                            if _pg:
                                _h, _b, _u = _pg
                                try:
                                    items = self._items(_h, _b)[:120]
                                except Exception:
                                    items = []
                    elif HOME_NBA_CACHE_ONLY:
                        items = []
                    else:
                        r = self.categoryContent("nba", 1, False, {})
                        items = list(r.get("list") or [])
                        if _G.get("nba_final") is not None:
                            items = list(_G["nba_final"])
                else:
                    items = list(final)      # ★ 永远取分类页最新结果、零请求
                if HOME_NBA_LIMIT and HOME_NBA_LIMIT > 0:
                    items = items[:HOME_NBA_LIMIT]
            else:
                final = _G.get("nba_page")
                if final:
                    html, base, _u = final
                elif HOME_NBA_CACHE_ONLY:
                    html, base = "", ""
                else:
                    html, base = "", ""
                    for p in _CAT_FALLBACKS.get("nba", []):
                        cu = _abs(p, SITE + "/")
                        h0, f0 = _fetch(cu, ref=SITE + "/",
                                        timeout=HOME_NBA_TIMEOUT, alt=False)
                        if h0 and self._items(h0, f0 or cu):
                            html, base = h0, (f0 or cu)
                            break
                if html:
                    items = self._items(html, base)
                    if HOME_NBA_RECENT and NBA_RECENT_ON:
                        items = [x for x in items if _recent_ok(x["vod_name"])]
                    items = items[:max(HOME_NBA_LIMIT, 12)]
        except Exception:
            items = list(_G.get("home_nba") or [])
        _G["home_nba"] = items
        _G["home_rev"] = _G.get("nba_rev", 0)
        return {'list': items}

    def _home(self):
        if _G["home"] is not None:
            return _G["home"]
        h, f = _fetch(SITE + "/", timeout=2, alt=False)
        _G["home"] = (h, f)
        return _G["home"]

    def _learn(self):
        if _G["learned"]:
            return
        _G["learned"] = True
        html, final = self._home()
        if not html:
            return
        for href, text in _links(html, final):
            nt = _norm(text)
            if not nt or len(nt) > 12:
                continue
            for k, name, _p in _CATS:
                if k in ("today", "live") or k in _G["cat_url"]:
                    continue
                nn = _norm(name)
                if nn and nn in nt and len(nt) <= len(nn) + 4:
                    _G["cat_url"][k] = href
                    break

    def _items(self, html, base):
        """★ 分类页/首页的比赛卡片。

       旧版强制标题含「录像|回放|集锦|十佳|精华|全场」，把 98 分类页里
       大量只写「腾讯原声 / 腾讯国语 / 英超第N轮 …vs…」的比赛整批丢掉，
       于是足球录像比原站少一大半、NBA 只剩「国语回放」那几场。
       现在只要求「像一条比赛条目」：含日期 或 含 vs/对阵。
       """
        out, seen = [], set()
        for href, text in _links(html, base):
            t = _clean(text)
            if not t or len(t) < 6 or len(t) > 110:
                continue
            has_date = re.search(r"\d{1,2}月\d{1,2}日|20\d{2}年|"
                                 r"\d{1,2}[-/]\d{1,2}", t)
            has_game = re.search(r"(?i)vs|对阵|\d{1,2}\s*[-:]\s*\d{1,2}", t)
            has_rec = re.search(r"录像|回放|全场|完整版|第[一二三四1-4]节", t)
            if not (has_date or has_game or has_rec):
                continue
            if _EP_SKIP.search(t) or href in seen or not _is98(href):
                continue
            if re.search(r"专区|频道|栏目|列表|排行榜|专题", t) and \
                    not (has_date or has_game):
                continue
            if re.search(r"直播|比分", t) and not re.search(r"录像|回放|全场", t):
                continue
            if DROP_HIGHLIGHTS and _HIGHLIGHT_SKIP.search(t):
                continue
            seen.add(href)
            dm = re.search(r"\d{1,2}月\d{1,2}日|20\d{2}年\d{1,2}月\d{1,2}日", t)
            _G.setdefault("title_full", {})[href] = t
            _sh = _short_title(t)
            out.append({"vod_id": _enc(href), "vod_name": _sh,
                        "vod_pic": "", "vod_remarks": _sh})
        return out

    def _guoyu_check(self, href):
        """★ 抓比赛详情页，判断有没有【国语回放】分组（微博组，py 能直取
        1080P）。腾讯国语/腾讯原声不算。返回 True / False / None(抓不到)。

        三层判据，抗源站改分组文案：
          ① 微博正文链接（最本质特征，分组改名也认得）
          ② 链接文本里的「国语回放 / 中文解说 / 微博回放」
          ③ 纯文本 [分组名]
        """
        ck = _G.setdefault("guoyu_cache", {})
        if href in ck:
            return ck[href]
        h, f = "", ""
        for attempt in range(max(GUOYU_RETRY, 0) + 1):
            try:
                h, f = _fetch(href, ref=SITE + "/", timeout=GUOYU_TIMEOUT,
                              alt=(GUOYU_ALT or attempt > 0))
                if h:
                    break
            except Exception:
                h, f = "", ""
        if not h:
            return None
        ok = False
        links = _links(h, f or href)
        for u, _inner in links:
            if _WB_POST_RE.search(u):
                ok = True
                break
        if not ok:
            for _u, inner in links:
                t = _clean(inner)
                if t and _GUOYU_POS.search(t) and not _GUOYU_OFF.search(t):
                    ok = True
                    break
        if not ok:
            for mm in re.finditer(r"[\[【]\s*([^\]】]{1,12})[\]】]", h):
                g = mm.group(1)
                if (_GUOYU_POS.search(g) and "腾讯" not in g and
                        "原声" not in g):
                    ok = True
                    break
        ck[href] = ok          # 只缓存 True / False
        return ok

    def _filter_guoyu(self, items):
        """★ 只保留「有国语回放」的比赛（parse=0 直连）。

        ★★ 旧版 9 秒一到就 break，剩下条目被静默放行（连标注都没有），
        源站一慢腾讯卡就整批混进来 —— 这就是「昨天有效今天失效」的根因。
        现在：每条都尽量拿到判定；实在拿不到也不无条件放行，按标题兜底
        把明确只有官方页的卡剔掉，其余保留并标「未校验」，全程留统计。
        """
        todo = items[:GUOYU_CHECK_LIMIT]
        res, lock = {}, threading.Lock()

        def work(it):
            href = _dec(it.get("vod_id", ""))
            if not href:
                return
            try:
                v = self._guoyu_check(href)
            except Exception:
                v = None
            with lock:
                res[href] = v

        t0 = time.time()
        for i in range(0, len(todo), GUOYU_WORKERS):
            batch = todo[i:i + GUOYU_WORKERS]
            ts = [threading.Thread(target=work, args=(it,), daemon=True)
                  for it in batch]
            for t in ts:
                try:
                    t.start()
                except Exception:
                    pass
            for t in ts:
                t.join(GUOYU_TIMEOUT * (max(GUOYU_RETRY, 0) + 1) + 1)
            if time.time() - t0 > GUOYU_TOTAL_TIMEOUT:
                break

        out = []
        st = {"total": len(items), "hit": 0, "no": 0,
              "fail": 0, "skip": 0, "title_drop": 0, "detail": []}
        for it in items:
            href = _dec(it.get("vod_id", ""))
            v = res.get(href) if href in res else "skip"
            if v is True:
                st["hit"] += 1
                st["detail"].append("✅ 有国语回放  " + it["vod_name"][:24])
                out.append(it)
                continue
            if v is False:
                st["no"] += 1
                st["detail"].append("❌ 明确无可直连线路  " + it["vod_name"][:24])
                continue
            if v is None:
                st["fail"] += 1
            else:
                st["skip"] += 1
            try:
                _full4hint = (_G.get("title_full") or {}).get(
                    _dec(str(it.get("vod_id", ""))), "")
            except Exception:
                _full4hint = ""
            hint = _title_guoyu_hint(
                _full4hint or (it.get("vod_name", "") + " " +
                               it.get("vod_remarks", "")))
            if hint is False:
                st["title_drop"] += 1
                st["detail"].append("❌ 抓不到但标题是官方页  " +
                                    it["vod_name"][:26])
                continue
            it = dict(it)
            it["vod_remarks"] = (str(it.get("vod_remarks", "")) +
                                 " · 未校验")[:40]
            st["detail"].append("⚠ 抓不到/超时，保守保留  " + it["vod_name"][:26])
            out.append(it)
        _G["guoyu_stat"] = st
        return out

    def _live(self, html, base):
        out, seen = [], set()
        for href, text in _links(html, base):
            t = _text(text)
            if not t or len(t) > 30:
                continue
            if not re.search(r"直播|无插件|插件|网页", t) or "比分直播" in t:
                continue
            if href in seen or not href.startswith("http"):
                continue
            seen.add(href)
            out.append({"vod_id": _enc(href), "vod_name": t,
                        "vod_pic": "", "vod_remarks": "直播线路"})
        return out[:16]

    def categoryContent(self, tid, pg, filter, extend):
        if not isinstance(extend, dict):
            try:
                extend = json.loads(extend) if isinstance(extend, str) and extend else {}
            except Exception:
                extend = {}
        result = {'list': [], 'page': pg, 'pagecount': 1,
                  'limit': 24, 'total': 0}
        try:
            pg = int(pg or 1)
            tid = str(tid)
            result['page'] = pg
            if tid not in set(SHOW_CATS):
                tid = _FALLBACK_TID

            html, final = self._home()
            if not html:
                return {'list': [], 'page': pg, 'pagecount': 1,
                        'limit': 24, 'total': 0}
            self._learn()

            if tid == 'live':
                items = self._live(html, final)
                g = str(extend.get('g') or '')
                if g:
                    items = [x for x in items if g in x['vod_name']] or items
                result.update({'list': items, 'limit': max(len(items), 1),
                               'total': max(len(items), 1)})
                return result
            cands = []
            u0 = _G["cat_url"].get(tid)
            if u0:
                cands.append(u0)
            for p in _CAT_FALLBACKS.get(tid, []):
                cu = _abs(p, final or SITE + "/")
                if cu not in cands:
                    cands.append(cu)
            best_html, best_final, best_url, best_n = "", "", "", -1
            for cu in cands[:2]:
                h2, f2 = _fetch(cu, ref=final or SITE + "/", timeout=3, alt=False)
                if not h2:
                    continue
                n2 = len(self._items(h2, f2 or cu))
                if n2 > best_n:
                    best_html, best_final, best_url, best_n = h2, (f2 or cu), cu, n2
                if n2 >= 12:        # 够多就不再试后面的，省时间
                    break
            url = u0 or ""
            if best_html:
                html, final = best_html, best_final
                url = _canon_cat_url(best_url, html, final)
                _G["cat_url"][tid] = url
                if tid == "nba" and pg == 1:
                    _G["nba_page"] = (html, final, url)

            if pg > 1:
                pu = _page_url(url or final, pg)
                if pu:
                    hp, fp = _fetch(pu, ref=final or SITE + "/", timeout=5)
                    if hp:
                        html, final = hp, (fp or pu)
                else:
                    for _ in range(min(pg - 1, 8)):
                        nx = _next_page(html, final)
                        if not nx:
                            break
                        h3, f3 = _fetch(nx, ref=final, timeout=5)
                        if not h3:
                            break
                        html, final = h3, (f3 or nx)
            items = self._items(html, final)

            recent_applied = False
            if NBA_RECENT_ON and tid in RECENT_ONLY_CATS:
                recent_applied = True
                items = [x for x in items if _recent_ok(x["vod_name"])]

            if NBA_ONLY_GUOYU and tid in GUOYU_ONLY_CATS:
                items = self._filter_guoyu(items)

            mx = _max_page(html, final)
            more = bool(_next_page(html, final) or
                        _page_url(url or final, pg + 1))
            if mx > 1:
                pc = mx
            else:
                pc = pg + 1 if more else pg
            result['pagecount'] = 1 if recent_applied else min(max(pc, pg), 30)
            result.update({'list': items[:120],
                           'limit': max(len(items), 24),
                           'total': max(len(items), 24)})
            if tid == "nba" and pg == 1 and best_html:
                _G["nba_final"] = list(result["list"])
                _G["nba_rev"] = _G.get("nba_rev", 0) + 1
        except Exception:
            result['list'] = []
        return result

    def _episodes(self, html, base):
        """98 详情页本身就是下一级目录：[国语回放] 第一节 … 指向外部播放页"""
        groups, seen = {}, set()
        for href, text in _links(html, base):
            t = _clean(text)
            if not t or len(t) < 9 or len(t) > 130:
                continue
            if not re.search(r'录像|回放|集锦|精华|第[一二三四1-4]节|全场', t):
                continue
            if _EP_SKIP.search(t) or not href.startswith("http"):
                continue
            if DROP_HIGHLIGHTS and _HIGHLIGHT_SKIP.search(t):
                continue
            m = re.match(r"^\s*[\[【(（]([^\]】)）]{1,12})[\]】)）]", t)
            if not m:
                continue
            g = m.group(1).strip()[:12]
            name = re.sub(r"^\s*[\[【(（][^\]】)）]{1,12}[\]】)）]\s*", "", t)
            short = re.search(r"第[一二三四1-4]节\s*录像|全场录像回放|"
                              r"全场回放|加时|完整版|录像回放", name)
            name = (short.group(0) if short else name)[:36]
            key = (g, href)
            if key in seen:
                continue
            seen.add(key)
            groups.setdefault(g, [])
            if len(groups[g]) < 24:
                groups[g].append((name, href))
        return dict((k, v) for k, v in groups.items() if v)

    def detailContent(self, array):
        vid = (str(array[0]) if isinstance(array, (list, tuple))
               else str(array)) if array else ""
        if not vid:
            return {'list': []}
        url = _dec(vid)
        if not url.startswith("http"):
            url = _abs(url, SITE + "/")
        html, final = "", ""
        try:
            html, final = _fetch(url, ref=SITE + "/", timeout=5)
        except Exception:
            pass
        mt = re.search(r"<title[^>]*>([\s\S]{1,200}?)</title>", html or "", re.I)
        _full = ((_G.get("title_full") or {}).get(url) or
                 (_G.get("title_full") or {}).get(_dec(vid)))
        title = _full or (_clean(mt.group(1)) if mt else url)

        eps = self._episodes(html, final or url) if html else {}
        if eps:
            ordered = _reorder_groups(eps.items(), NEAR_SORT_ORDER)
            _days = _game_days(title)
            _is_old = (OLD_SORT_ON and _days is not None and
                       _days >= OLD_SORT_AFTER_DAYS)
            if _is_old:
                ordered = sorted(ordered,
                                 key=lambda kv: _old_group_rank(kv[0]))
            shows, urls = [], []
            for g, lst in ordered:
                if _DROP_GROUP.search(str(g)):
                    continue
                shows.append(g)
                urls.append("#".join("%s$%s" % (n, _enc(u)) for n, u in lst))
            wb_n = sum(1 for v in eps.values() for _n, u in v if _is_weibo(u))
            _head = ("【本场分节】%d 个线路 / %d 集（微博 %d 集）。"
                     % (len(eps), sum(len(v) for v in eps.values()), wb_n))
            desc = _head + (
                (("【三天以前(含当天)/距今>=%d天】腾讯国语 → 腾讯原声 → 国语回放。" %
                  OLD_SORT_AFTER_DAYS)
                 if _is_old else
                 ("【最近%d天含当天】国语回放 → 腾讯国语 → 腾讯原声；"
                  "国语回放 1080P 直连；腾讯等官方页由订阅顶层 parses 解析。" %
                  OLD_SORT_AFTER_DAYS)))
            play_from = "$$$".join(shows)
            play_url = "$$$".join(urls)
        else:
            s = _unesc(html or "")
            streams = []
            for m in _MEDIA_RE.finditer(s):
                if m.group(0) not in streams:
                    streams.append(m.group(0))
            if streams:
                play_from = "98直连"
                play_url = "#".join("线路%d$%s" % (i + 1, _enc(u))
                                    for i, u in enumerate(streams[:8]))
            else:
                play_from = "原网页播放"
                play_url = "打开播放页$" + _enc(final or url)
            desc = "98直播吧 · 外链资源"
        return {'list': [{
            "vod_id": vid, "vod_name": title, "vod_pic": "",
            "type_name": "体育", "vod_year": "", "vod_area": "",
            "vod_remarks": "98直播吧 · 外链资源", "vod_actor": "",
            "vod_director": "",
            "vod_content": (("完整比赛名：" + _full + "\n\n") if _full
                            else "") + desc,
            "vod_play_from": play_from, "vod_play_url": play_url}]}

    def searchContent(self, key, quick, pg='1'):
        videos = []
        try:
            kw = str(key or "").strip()
            if kw:
                html, final = self._home()
                _items_all = self._items(html, final)
                _fulls = _G.get("title_full") or {}
                videos = [x for x in _items_all
                          if kw in x['vod_name'] or
                          kw in _fulls.get(_dec(x['vod_id']), '')][:40]
        except Exception:
            videos = []
        result = {'list': videos}
        return result

    def playerContent(self, flag, id, vipFlags):
        """★ 官方视频(腾讯国语/腾讯原声等)：最优先、py 零动作。
           官方页不能直连 → 不试直连、不取流、不探测，原样极简交壳
           (parse=1 + url + header，零 msg)。壳自己按「超级解析 →
           失败自动走 https 解析」完成，顺序由壳决定。

        ★ 其余页面（微博国语回放等）：py 直取 1080P 直链 parse=0；
           取不到时 ② 一律先交壳解析 ③ 同一集重试才试订阅 parses。
        """
        headers = {'User-Agent': _UA, 'Referer': SITE + '/'}
        target = ''
        try:
            raw = str(id or "").strip()
            target = _dec(raw)
            if not target.startswith("http"):
                target = _abs(target, SITE + "/")
            if _is_official(target):
                _G["official_trace"] = ["直接官方页: " + target[:160],
                                        "★ 最终交壳: " + target[:160]]
                return _official_to_shell(target, headers)

            if _OFFICIAL_GROUP.search(str(flag or "")) and not _is_weibo(target):
                return _resolve_official(target, headers)

            if _stream_ok(target):
                return {"parse": 0, "playUrl": "", "url": target,
                        "jx": 0, "header": headers, "format": 'video/mp4'}

            if _is_weibo(target):
                best, sc = _weibo_resolve(target)
                if best:
                    headers['Referer'] = 'https://weibo.com/'
                    return {"parse": 0, "playUrl": "", "url": best,
                            "jx": 0, "header": headers, "format": 'video/mp4'}
                return _fallback_parse(
                    target,
                    "微博直链未取到（" + "；".join(_G["wb_log"][-3:]) + "）",
                    self._fb_headers(target, headers))

            if _is98(target):
                h, f = _fetch(target, ref=SITE + "/", timeout=4)
                page = f or target
                if h:
                    for href, _t in _links(h, page):
                        if _is_weibo(href):
                            best, sc = _weibo_resolve(href)
                            if best:
                                headers['Referer'] = 'https://weibo.com/'
                                return {"parse": 0, "playUrl": "", "url": best,
                                        "jx": 0, "header": headers,
                                        "format": 'video/mp4'}
                        if _is_official(href):
                            return _official_to_shell(href, headers)
                    for real in _official_urls(h + "\n" + str(f or ""), page):
                        _G["official_trace"] = [
                            "中转页(双保险): " + str(target)[:150],
                            "★ 还原到: " + real[:160]]
                        return _official_to_shell(real, headers)
                    m = _MEDIA_RE.search(_unesc(h))
                    if m:
                        return {"parse": 0, "playUrl": "", "url": m.group(0),
                                "jx": 0, "header": headers, "format": 'video/mp4'}
                if _is_official(page):
                    return _official_to_shell(page, headers)
                _G["official_trace"] = [
                    "中转页未抠到官方页: " + str(target)[:150],
                    "fetch final: " + str(f or "无")[:120],
                    "⚠ 交壳的是中转页 —— 壳很可能报解析失败，请把这几行发来"]
                return _fallback_parse(
                    page, "98中转页未取到内联/微博直链",
                    self._fb_headers(page, headers))

            return _fallback_parse(
                target, "第三方页面",
                self._fb_headers(target, headers))
        except Exception as e:
            return _fallback_parse(
                target or str(id or ""),
                "播放异常 " + str(e)[:60],
                self._fb_headers(target, headers))

    @staticmethod
    def _fb_headers(page, headers):
        """兜底时把 Referer 换成原始播放页域，解析接口/壳嗅探更容易通过。"""
        try:
            p = urllib.parse.urlsplit(page)
            if p.scheme and p.netloc:
                headers = dict(headers)
                headers['Referer'] = p.scheme + "://" + p.netloc + "/"
        except Exception:
            pass
        return headers

    def localProxy(self, param):
        return [200, "video/MP2T", ""]

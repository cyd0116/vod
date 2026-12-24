"""
@header({
  searchable: 1,
  filterable: 1,
  quickSearch: 1,
  title: '中央电视台',
  lang: 'hipy'
})
"""

#coding=utf-8
#!/usr/bin/python
import sys
sys.path.append('..') 
from base.spider import Spider
import json
import time
import base64
import re
from urllib import request, parse
import urllib
import urllib.request
import time

_YSP_COLUMNS = [
	("10492","新闻联播","skmna7n7ptliakk","2026/9/17期"),
	("10151","焦点访谈","r8ap1hpwf7licpc","2026/9/17期"),
	("10031","今日说法","sxcrcv4u3ulhveo","2026/9/17期"),
	("10028","百家讲坛","rc2u01hhflli74n","2026/9/17期"),
    ("10469","味道","02lfcgumxam3qmm","2026/9/28期"),
    ("10013","健康之路","psxk7xeop4m89a5","2026/10/01期"),
	("10526","新闻1+1","96ig3h0e81lijcn","2026/9/17期"),
	("10136","今日亚洲","712anafdu5li58w","2026/9/15期"),
	("10747","新闻直播间","a1v7a9etuhlfra1","2026/9/17期"),
	("10050","走遍中国","rq6d67e7bxli4xs","2026/9/16期"),
	("10819","2026美加墨世界杯","f5tsldorccggid3","2026/7/20期"),
	("10016","天下足球","rpahzcz795kzvvp","2026/9/7期"),
	("10022","对话","8p2ernljp5kwd5g","2026/9/5期"),
	("10029","今日关注","dhbnqvwo2bliiym","2026/9/17期"),
	("10111","鲁健访谈","5nuax203bul6hgm","2026/9/11期"),
	("10205","军事纪实","hoqwpuzr4elhjnw","2026/9/16期"),
	("10224","中国经济大讲堂","ijeucmc76xlafz8","2026/9/13期"),
	("10366","生命线","qix0uf2ltm77fzb","2025/12/13期"),
	("10490","新闻调查","r1m5gjkggjl99u4","2026/9/12期"),
	("10497","面对面","sz7563ljzyky6le","2026/9/6期"),
	("10501","法治在线","hu5q09a0ijlhvpt","2026/9/17期"),
	("10507","每周质量报告","8q2jq68cnwlafsd","2026/9/13期"),
	("10508","新闻周刊","w7rzb2vw7gkwevi","2026/9/5期"),
	("10509","世界周刊","q8unmwa474lb7g8","2026/9/13期"),
	("10514","北京2022","yduyns88fwrylxn","2023/3/16期"),
	("10567","《守护明天》第四季","7189hznzc385fba","10期全"),
	("10577","国防故事","rx9ve1gbrwlhjch","2026/9/16期"),
	("10624","秘密大改造","sfe3yubrir6ag46","12期全"),
	("10625","北京2022冬奥会","8xiostygjc6b4ua","31期全"),
	("10626","《故事里的中国》第三季","ewuii0wdekbklfu","2022/5/8期"),
	("10635","国家宝藏","34ikzq21lf4erfa","10期全"),
	("10640","五环纪事","d10hdn0n5vet6it","2024/6/5期"),
	("10645","2021-2022赛季CBA联赛","to7adonhbsay2vc","308期全"),
	("10646","国家宝藏·展演季","5mdupnecx9536p0","11期全"),
	("10647","好戏连连看","d1xsynagjonydtb","2022/12/30期"),
	("10649","奥林匹克人","7vhvezxtx06obrp","2022/2/1期"),
	("10651","2021“汉语桥”","ubteijdcohaoqu5","2021/11/2期"),
	("10654","奥秘无穷","was92fkdc2cswrd","2026/3/29期"),
	("10655","2021/22赛季德甲联赛","a8si2aitz47kbbi","2022/2/13期"),
	("10656","艺术里的奥林匹克","970h8tnbxnlb697","2026/9/13期"),
	("10657","《守护明天》第五季","605dsp6gf43belo","10期全"),
	("10658","2021年斯诺克英国锦标赛","dcurvfrxhg7jt9v","33期全"),
	("10659","2021/22赛季意甲联赛","b3454gtlvucakh0","36期全"),
	("10660","2021/22赛季法甲联赛","kg5uthtb5r7k75h","2022/2/7期"),
	("10661","《秘密大改造》第二季","gy1zafuvmc497nv",""),
	("10674","中国电影报道","cvc707ty7kk2hi6","2026/8/19期"),
	("10682","乡村振兴中国行","hj1zafi09ebfckm","2026/3/6期"),
	("10685","高端访谈","7i1tvivq49l7f6b","2026/9/11期"),
	("10725","健康中国","srijdlkrfzkzlvp","2026/9/6期"),
	("10780","《中国国宝大会》第四季","30ambc8qtyagf8g","2026/2/14期"),
]
_YSP_COLUMNS = [(lid, name, cid, '') for lid, name, cid, rem in _YSP_COLUMNS]
_YSP_COLUMNS_MAP = {lid:(name,cid,rem) for lid,name,cid,rem in _YSP_COLUMNS}

class _YspPB:
	__slots__ = ("d","o")
	def __init__(self, d, o=0):
		self.d=d; self.o=o
	def varint(self):
		v=0; sh=0
		while self.o < len(self.d):
			b=self.d[self.o]; self.o+=1
			v |= (b & 0x7f) << sh
			if not (b & 0x80): return v
			sh += 7
		return v
	def read(self):
		out=[]
		while self.o < len(self.d):
			tag=self.varint(); fnum=tag>>3; wt=tag&7
			if wt==0: val=self.varint()
			elif wt==2:
				ln=self.varint(); val=self.d[self.o:self.o+ln]; self.o+=ln
			elif wt==1: val=self.d[self.o:self.o+8]; self.o+=8
			elif wt==5: val=self.d[self.o:self.o+4]; self.o+=4
			else: break
			out.append((fnum,wt,val))
		return out

_YSP_SEARCH = "https://csapi.yangshipin.cn/voapi/omsotm/v2/search"
_YSP_HDRS = {"yspappid":"539073109","platform":"109","app-platform":"m","app-version":"1.0.0","User-Agent":"Mozilla/5.0"}

def _ysp_s(b):
	try: return b.decode("utf-8","ignore")
	except Exception: return ""

def _ysp_vid_of(av):
	vid=None; ep=None
	for fn,wt,val in av:
		if wt==2 and isinstance(val,bytes):
			if fn==6: vid=_ysp_s(val)
			elif fn==1:
				for f2,w2,v2 in _YspPB(val).read():
					if w2==2: vid=_ysp_s(v2)
					elif w2==0: ep=v2
			elif fn==2: ep=_ysp_s(val)
		elif wt==0 and fn==9: ep=val
	return vid, ep

def _ysp_search(title, size=20):
	import urllib.parse, ssl
	url="%s?type=0&query=%s&page=1&size=%d" % (_YSP_SEARCH, urllib.parse.quote(title), size)
	req=urllib.request.Request(url, headers=_YSP_HDRS)
	ctx=ssl._create_unverified_context()
	d=urllib.request.urlopen(req, timeout=20, context=ctx).read()
	data=None
	for fn,wt,val in _YspPB(d).read():
		if fn==2 and wt==2: data=_YspPB(val).read()
	if not data: return []
	albums=[]
	for fn,wt,val in data:
		if fn!=1 or wt!=2: continue
		for f3,w3,v3 in _YspPB(val).read():
			if f3!=3 or w3!=2: continue
			a=_YspPB(v3).read()
			alb={"cid":"","title":"","descr":"","vids":[]}
			for f4,w4,v4 in a:
				if f4==3 and w4==2: alb["cid"]=_ysp_s(v4)
				elif f4==4 and w4==2: alb["title"]=_ysp_s(v4)
				elif f4==6 and w4==2: alb["descr"]=_ysp_s(v4)
				elif f4==17 and w4==2 and _ysp_s(v4).startswith('http'): alb["cover"]=_ysp_s(v4)
				elif f4==10 and w4==2:
					vid,ep=_ysp_vid_of(_YspPB(v4).read())
					alb["vids"].append({"ep":ep,"vid":vid})
			if alb.get("cid"): albums.append(alb)
	return albums

import hashlib as _hl, random as _rd
_YSP_TOKEN_URL  = "https://h5access.yangshipin.cn/web/open/token"
_YSP_PGUID      = "mu1k3hl8_8zhsvo0vhwn"
_YSP_PCOOKIE    = ("guid=%s; versionName=99.99.99; versionCode=999999; vplatform=109; platformVersion=Chrome; deviceModel=108; newLogin=1; pc_version=1.1.16; _abfpc=951791353206c47aa9fc22c73c8c99618fd54a77_2.0; cna=16fbd097dc393531d33a81a1a558e99b" % _YSP_PGUID)
_YSP_PC_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36 Edg/146.0.0.0")
_YSP_M_UA  = ("Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 "
              "Chrome/91.0.4472.120 Mobile Safari/537.36")
_YSP_API_CFG = (
    ('pc',  'https://csapi.yangshipin.cn/voapi/omsot/media/v2/program',
     '519748109', 'https://yangshipin.cn/', 'https://yangshipin.cn',
     _YSP_PC_UA, 'yangshipin.cn', '519748109'),
    ('pc_mix', 'https://csapi.yangshipin.cn/voapi/omsot/media/v2/program',
     '519748109', 'https://yangshipin.cn/', 'https://yangshipin.cn',
     _YSP_PC_UA, 'm.yangshipin.cn', '539073109'),
    ('m',   'https://csapi.yangshipin.cn/voapi/omsotm/media/v2/program',
     '539073109', 'https://m.yangshipin.cn/static/m/pool', 'https://m.yangshipin.cn',
     _YSP_M_UA, 'm.yangshipin.cn', '539073109'),
)
_YSP_SEQID = [160]
_YSP_PROG_CID   = {"电视栏目":"program_library","纪录片":"program_cid_774","特别节目":"program_cid_777",
                    "动画片":"program_cid_775","电视剧":"program_cid_776","电影":"program_cid_778"}
_YSP_TABS = ("电视栏目", "纪录片", "特别节目")

_YSP_DEBUG = False
_YSP_DIAG = []
def _ysp_diag(tag, msg):
	line = '[YSP:%s] %s' % (tag, str(msg)[:1200])
	_YSP_DIAG.append(line)
	if len(_YSP_DIAG) > 400:
		del _YSP_DIAG[:200]
	if _YSP_DEBUG:
		try: print(line)
		except Exception: pass

_YSP_FHD_FN_RE = re.compile(r'gdvz10004|fhd|1080', re.I)

_YSP_DEVICE_GUID = 'mwr5lv3x_wood5lcnd1'

_YSP_CID_VID_CACHE = {}

def _ysp_play_payload(jo):
	if not isinstance(jo, dict):
		return {}, '', {}
	payload = jo
	inner = jo.get('data')
	if isinstance(inner, dict) and ('vl' in inner or 'exem' in inner or 'fl' in inner):
		payload = inner
	ep = payload.get('extended_param') or jo.get('extended_param') or ''
	if not isinstance(ep, str):
		ep = ''
	fl_map = {}
	try:
		for fi in ((payload.get('fl') or {}).get('fi') or []):
			if not isinstance(fi, dict):
				continue
			name = str(fi.get('name') or '')
			cn = str(fi.get('cname') or '')
			h = 0
			mm = re.search(r'(\d{3,4})P', cn)
			if mm:
				h = int(mm.group(1))
			if not h:
				idv = fi.get('id')
				h = {10002: 480, 10003: 720, 10004: 1080}.get(idv, 0)
			if name and h:
				fl_map[name] = h
	except Exception:
		pass
	return payload, ep, fl_map

_YSP_DEFN_VIP = ('shd', 'fhd', 'sd')

_YSP_COLUMN_ALL = '全部'
_YSP_TAB_ALIASES = {'全部': '电视栏目', '': '电视栏目'}
_YSP_LIBRARY_ITYPE_ORDER = ('全部','综合','财经','综艺','中文国际','体育','电影','国防军事',
                            '电视剧','科教','戏曲','社会与法','新闻','少儿','音乐','奥林匹克','农业农村')

_YSP_LIB_ITYPE = {
	'10492':'新闻','10151':'新闻','10031':'社会与法','10028':'科教','10469':'科教',
	'10013':'科教','10526':'新闻','10136':'中文国际','10747':'新闻','10050':'中文国际',
	'10819':'体育','10016':'体育','10022':'财经','10029':'中文国际','10111':'中文国际',
	'10205':'国防军事','10224':'财经','10366':'社会与法','10490':'新闻','10497':'新闻',
	'10501':'社会与法','10507':'财经','10508':'新闻','10509':'新闻','10514':'奥林匹克',
	'10567':'社会与法','10577':'国防军事','10624':'综合','10625':'奥林匹克','10626':'综艺',
	'10635':'综艺','10640':'奥林匹克','10645':'体育','10646':'综艺','10647':'戏曲',
	'10649':'奥林匹克','10651':'中文国际','10654':'科教','10655':'体育','10656':'奥林匹克',
	'10657':'社会与法','10658':'体育','10659':'体育','10660':'体育','10661':'综合',
	'10674':'电影','10682':'农业农村','10685':'新闻','10725':'科教','10780':'综艺',
}
_YSP_FILTER_MAP = {
    'program_cid_776': {
        'drama_types': {
            '全部': '-1',
            '历史': '546',
            '军事': '542',
            '武侠': '556',
            '偶像': '541',
            '爱情': '557',
            '刑侦': '543',
            '古装': '547',
            '喜剧': '548',
            '奇幻': '549',
            '家庭': '550',
            '悬疑': '552',
            '战争': '554',
            '剧情': '544',
            '青春': '577',
            '神话': '559',
            '都市': '564',
            '农村': '591',
            '更多': '0',
        },
        'first_onlinetime': {
            '全部': '-1',
            '2026': '2026',
            '2025': '2025',
            '2024': '2024',
            '2023': '2023',
            '2022': '2022',
            '2021': '2021',
            '2020': '2020',
            '2019': '2019',
            '2018': '2018',
            '2017': '2017',
            '2016': '2016',
            '2015': '2015',
            '2014': '2014',
            '2013': '2013',
            '2012': '2012',
            '2011': '2011',
            '2010': '2010',
            '2009': '2009',
            '2008': '2008',
            '2007': '2007',
            '2006': '2006',
            '2005': '2005',
            '更早': '0',
        },
        'area_id': {
            '全部': '-1',
            '中国大陆': '730',
            '中国香港': '229',
            '中国台湾': '168',
            '美国': '214',
            '英国': '218',
            '泰国': '202',
        },
        'image_icon': {
            '全部': '-1',
            '会员': '926',
            '免费': '0',
        },
        'sort': {
            '最新': '6',
            '最热': '10',
            '高赞': '9',
            '最畅销': '11',
        },
    },
    'program_cid_777': {
        'special_program_type': {
            '全部': '-1',
            '综艺': '908',
            '资讯': '909',
            '文史': '910',
            '教育': '911',
            '体育': '912',
            '社会': '913',
            '法治': '914',
            '自然': '915',
            '更多': '0',
        },
        'first_onlinetime': {
            '全部': '-1',
            '2026': '2026',
            '2025': '2025',
            '2024': '2024',
            '2023': '2023',
            '2022': '2022',
            '2021': '2021',
            '2020': '2020',
            '2019': '2019',
            '2018': '2018',
            '更早': '0',
        },
        'area_id': {
            '全部': '-1',
            '中国大陆': '730',
            '其他': '0',
        },
        'image_icon': {
            '全部': '-1',
            '会员': '926',
            '免费': '0',
        },
        'sort': {
            '最新': '6',
            '最热': '10',
        },
    },
    'program_library': {
        'itype': {
            '全部': '-1',
            '综合': '757',
            '财经': '758',
            '综艺': '759',
            '中文国际': '760',
            '体育': '761',
            '电影': '762',
            '国防军事': '763',
            '电视剧': '764',
            '科教': '766',
            '戏曲': '767',
            '社会与法': '768',
            '新闻': '769',
            '少儿': '770',
            '音乐': '771',
            '奥林匹克': '1394',
            '农业农村': '773',
        },
        'sort': {
            '最新': '6',
            '最热': '10',
        },
    },
    'program_cid_778': {
        'cctvfilm_type': {
            '全部': '-1',
            '传记': '500',
            '伦理': '501',
            '冒险': '502',
            '武侠': '518',
            '动作': '504',
            '爱情': '519',
            '历史': '506',
            '喜剧': '507',
            '奇幻': '508',
            '战争': '513',
            '恐怖': '510',
            '悬疑': '511',
            '科幻': '521',
            '犯罪': '520',
            '动画': '505',
            '励志': '533',
            '剧情': '503',
            '更多': '0',
        },
        'first_onlinetime': {
            '全部': '-1',
            '2026': '2026',
            '2025': '2025',
            '2024': '2024',
            '2023': '2023',
            '2022': '2022',
            '2021': '2021',
            '2020': '2020',
            '2019': '2019',
            '2018': '2018',
            '2017': '2017',
            '2016': '2016',
            '2015': '2015',
            '2014': '2014',
            '2013': '2013',
            '2012': '2012',
            '2011': '2011',
            '2010': '2010',
            '2009': '2009',
            '2008': '2008',
            '2007': '2007',
            '2006': '2006',
            '2005': '2005',
            '更早': '0',
        },
        'area_id': {
            '全部': '-1',
            '中国大陆': '730',
            '美国': '214',
            '中国香港': '229',
            '日本': '192',
            '英国': '218',
            '泰国': '202',
            '印度': '166',
            '其他': '0',
        },
        'image_icon': {
            '全部': '-1',
            '会员': '926',
            '免费': '0',
        },
        'sort': {
            '最新': '6',
            '最热': '10',
            '最畅销': '11',
        },
    },
    'program_cid_774': {
        'documentary_types': {
            '全部': '-1',
            '文史': '900',
            '自然': '901',
            '美食': '902',
            '军事': '899',
            '科技': '903',
            '体育': '904',
            '健康': '905',
            '农业': '906',
            '旅游': '907',
            '社会': '937',
            '更多': '0',
        },
        'first_onlinetime': {
            '全部': '-1',
            '2026': '2026',
            '2025': '2025',
            '2024': '2024',
            '2023': '2023',
            '2022': '2022',
            '2021': '2021',
            '2020': '2020',
            '2019': '2019',
            '2018': '2018',
            '2017': '2017',
            '2016': '2016',
            '2015': '2015',
            '2014': '2014',
            '2013': '2013',
            '2012': '2012',
            '2011': '2011',
            '2010': '2010',
            '2009': '2009',
            '2008': '2008',
            '2007': '2007',
            '2006': '2006',
            '2005': '2005',
            '更早': '0',
        },
        'area_id': {
            '全部': '-1',
            '中国大陆': '730',
            '美国': '214',
            '日本': '192',
            '韩国': '228',
            '英国': '218',
            '其他': '0',
        },
        'image_icon': {
            '全部': '-1',
            '会员': '926',
            '免费': '0',
        },
        'sort': {
            '最新': '6',
            '最热': '10',
            '最畅销': '11',
        },
    },
    'program_cid_775': {
        'childhood_types': {
            '全部': '-1',
            '益智': '703',
            '冒险': '704',
            '合家欢': '709',
            '竞技': '717',
            '少年': '724',
            '真人': '714',
            '魔幻科幻': '718',
            '战斗': '719',
            '儿童故事': '725',
            '更多': '0',
        },
        'first_onlinetime': {
            '全部': '-1',
            '2026': '2026',
            '2025': '2025',
            '2024': '2024',
            '2023': '2023',
            '2022': '2022',
            '2021': '2021',
            '2020': '2020',
            '2019': '2019',
            '2018': '2018',
            '2017': '2017',
            '2016': '2016',
            '2015': '2015',
            '2014': '2014',
            '2013': '2013',
            '2012': '2012',
            '2011': '2011',
            '2010': '2010',
            '2009': '2009',
            '2008': '2008',
            '2007': '2007',
            '2006': '2006',
            '2005': '2005',
            '更早': '0',
        },
        'area_id': {
            '全部': '-1',
            '中国大陆': '730',
            '美国': '214',
            '日本': '192',
            '英国': '218',
            '欧美': '196',
            '其他': '0',
        },
        'sort': {
            '最新': '6',
            '最热': '10',
        },
    },
}
_YSP_TOKEN_CACHE = {}

def _ysp_extval(extend, key):
	if not isinstance(extend, dict):
		return ''
	v = extend.get(key, '')
	if isinstance(v, dict):
		return v.get('v') or v.get('n') or ''
	return v or ''

def _ysp_build_fv(pcid, tid, extend):
	fmap = _YSP_FILTER_MAP.get(pcid, {})
	type_key = {'电视栏目':'itype', '纪录片':'documentary_types', '特别节目':'special_program_type',
	            '电视剧':'drama_types', '动画片':'childhood_types', '电影':'cctvfilm_type'}.get(tid, '')
	def _v(k, val, default='-1'):
		if not val or val == '全部':
			return default
		m = fmap.get(k, {})
		if val in m:
			return m[val]
		if str(val).isdigit():
			return str(val)
		return default
	parts = ['d11=%s' % pcid]
	if type_key:
		parts.append('%s=%s' % (type_key, _v(type_key, _ysp_extval(extend, 'datafl-sc'))))
	if tid != '电视栏目':
		parts.append('first_onlinetime=%s' % _v('first_onlinetime', _ysp_extval(extend, 'datanf-year')))
		parts.append('area_id=%s' % _v('area_id', _ysp_extval(extend, 'datadq-area')))
		parts.append('image_icon=%s' % _v('image_icon', _ysp_extval(extend, 'datahy-icon')))
	parts.append('sort=%s' % _v('sort', _ysp_extval(extend, 'datapa-sort'), default='6'))
	return '&'.join(parts)

def _ysp_filters_config():
	def row(key, name, pcid, fkey, order=None, first=None):
		seq = list(_YSP_FILTER_MAP.get(pcid, {}).get(fkey, {}).keys())
		if order:
			seq = [x for x in order if x in seq] + [x for x in seq if x not in order]
		if first:
			if first in seq:
				seq.remove(first)
			seq.insert(0, first)
		return {"key": key, "name": name, "value": [{"n": x, "v": x} for x in seq]}
	doc, sp, tv = 'program_cid_774', 'program_cid_777', 'program_library'
	return {
		"电视栏目": [row('datafl-sc', '分类', tv, 'itype',
		                 order=_YSP_LIBRARY_ITYPE_ORDER, first=_YSP_COLUMN_ALL),
		             row('datapa-sort', '排序', tv, 'sort')],
		"纪录片": [row('datafl-sc', '类型', doc, 'documentary_types', first=_YSP_COLUMN_ALL),
		           row('datanf-year', '年份', doc, 'first_onlinetime', first=_YSP_COLUMN_ALL),
		           row('datadq-area', '地区', doc, 'area_id', first=_YSP_COLUMN_ALL),
		           row('datahy-icon', '会员', doc, 'image_icon', first=_YSP_COLUMN_ALL),
		           row('datapa-sort', '排序', doc, 'sort')],
		"特别节目": [row('datafl-sc', '类型', sp, 'special_program_type', first=_YSP_COLUMN_ALL),
		             row('datanf-year', '年份', sp, 'first_onlinetime', first=_YSP_COLUMN_ALL),
		             row('datadq-area', '地区', sp, 'area_id', first=_YSP_COLUMN_ALL),
		             row('datahy-icon', '会员', sp, 'image_icon', first=_YSP_COLUMN_ALL),
		             row('datapa-sort', '排序', sp, 'sort')],
	}

def _ysp_fv_candidates(pcid, tid, extend):
	fv = _ysp_build_fv(pcid, tid, extend)
	if tid == '电视栏目':
		try:
			parts = dict(x.split('=', 1) for x in fv.split('&') if '=' in x)
			if parts.get('itype', '-1') != '-1':
				fv = 'itype=%s&sort=%s&d11=%s' % (
					parts.get('itype', '-1'), parts.get('sort', '6'), pcid)
		except Exception:
			pass
	return [fv]

def _ysp_prs(n):
	return ''.join(_rd.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))

def _ysp_get_token(cfg=None):
	if cfg is None:
		cfg = _YSP_API_CFG[0]
	_tag, _url, appid, referer, origin, ua, _dom, _sigappid = cfg
	now = time.time()
	c = _YSP_TOKEN_CACHE.get(appid)
	if c and c["tk"] and now - c["ts"] < 240:
		return c["tk"]
	import ssl
	ts  = str(int(time.time()*1000)); rnd = _ysp_prs(16)
	url = ("%s?yspappid=%s&guid=%s&vappid=59306155&"
	       "vsecret=b42702bf7309a179d102f3d51b1add2fda0bc7ada64cb801&"
	       "raw=1&version=v1&ts=%s&rnd=%s" % (_YSP_TOKEN_URL, appid, _YSP_PGUID, ts, rnd))
	hdr = {"User-Agent":ua, "Referer":referer, "Origin":origin,
	       "Accept":"*/*", "Content-Type":"application/json"}
	ctx = ssl._create_unverified_context()
	try:
		d  = urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=20, context=ctx).read().decode('utf-8','replace')
		tk = json.loads(d).get('data',{}).get('token')
	except Exception:
		tk = None
	if tk:
		_YSP_TOKEN_CACHE[appid] = {"tk":tk, "ts":now}
	return tk

def _ysp_date_issue(s):
	s = str(s or '')
	m = re.search(r'(?<!\d)(20\d{2})[/\-.](\d{1,2})[/\-.](\d{1,2})(?!\d)', s)
	if m:
		return '%d/%d/%d期' % (int(m.group(1)), int(m.group(2)), int(m.group(3)))
	m = re.search(r'(?<!\d)(20\d{2})(\d{2})(\d{2})(?!\d)', s)
	if m:
		return '%d/%d/%d期' % (int(m.group(1)), int(m.group(2)), int(m.group(3)))
	return ''

def _ysp_remarks(d):
	strs = [(fn, x.strip()) for fn, vals in d.items() for x in vals if isinstance(x, str) and x.strip()]
	for fn, s in strs:
		if '期' not in s:
			continue
		dt = _ysp_date_issue(s)
		if dt:
			return dt
		mm = re.search(r'\d+\s*期全', s)
		if mm and len(s) < 24:
			return mm.group(0)
	for fn, s in strs:
		if len(s) > 24:
			continue
		mm = re.search(r'更新至\s*\d+\s*集|\d+\s*集全|\d+\s*集', s)
		if mm:
			return mm.group(0)
	u = (d.get(12) or [None])[0]
	n = (d.get(11) or [None])[0]
	if isinstance(u, int):
		if 20000101 <= u <= 20991231:
			return _ysp_date_issue(u)
		if isinstance(n, int) and 0 < u < n:
			return '更新至%d集' % u
		return '%d集全' % u
	if isinstance(n, int) and n > 0:
		return '%d集全' % n
	return ''

_CID_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_\-]{5,63}$')
_YSP_ID_RE = re.compile(r'^(?:[0-9]{4,20}|[A-Za-z0-9][A-Za-z0-9_\-]{4,63})$')
_YSP_CFG_ID_RE = re.compile(
    r'^(?:d11|program_library|program_cid_\d+|itype|sort|filterValue|'
    r'first_onlinetime|area_id|image_icon|childhood_types|drama_types|'
    r'documentary_types|special_program_type|cctvfilm_type|pageSizeT|pageSize|'
    r'page|cid|pcid|d11_key|value|key|type|total|num|count)$', re.I)
_YSP_CFG_TITLE = {
    '电视栏目','纪录片','特别节目','电视剧','电影','动画片','全部',
    'd11','program_library','itype','sort','filterValue','first_onlinetime','area_id',
    'image_icon','childhood_types','drama_types','documentary_types',
    'special_program_type','cctvfilm_type','pageSizeT','pageSize','page','cid','pcid',
    'key','value','type','total','最新','最热','会员','免费',
}
_YSP_CFG_TITLE.update({'栏目' + '大全', '节目' + '大全'})
_YSP_CFG_TITLE.update(set(_YSP_LIBRARY_ITYPE_ORDER))

def _ysp_pb_walk(buf, depth=0, maxdepth=7):
	if depth > maxdepth or not isinstance(buf, (bytes, bytearray)) or len(buf) < 2:
		return
	try:
		fields = _YspPB(bytes(buf)).read()
	except Exception:
		return
	yield depth, fields
	for fn, wt, v in fields:
		if wt == 2 and isinstance(v, (bytes, bytearray)) and len(v) > 2:
			for x in _ysp_pb_walk(v, depth + 1, maxdepth):
				yield x

def _ysp_item_from_fields(fields):
	d = {}
	order = []
	nested = []
	for fn, wt, v in fields:
		if wt == 2 and isinstance(v, (bytes, bytearray)):
			s = _ysp_s(v)
			if s and sum(1 for c in s if ord(c) < 32) == 0:
				d.setdefault(fn, []).append(s); order.append((fn, s))
			else:
				nested.append(v)
		elif wt == 0:
			d.setdefault(fn, []).append(v)
	cover, cid_cands, title_cands = '', [], []
	def take(s):
		if s.startswith('http') or 'jietufengmian' in s or '/1080' in s:
			return ('cover', s)
		if _YSP_CFG_ID_RE.match(s):
			return ('skip', s)
		if _YSP_ID_RE.match(s) and not re.search(r'[\u4e00-\u9fff]', s):
			return ('cid', s)
		if s in _YSP_CFG_TITLE or s.isdigit() or len(s) > 60:
			return ('skip', s)
		if re.search(r'[\u4e00-\u9fff]', s):
			return ('title', s)
		return ('skip', s)
	for fn, s in sorted(order, key=lambda x: x[0]):
		kind, s = take(s)
		if kind == 'cover' and not cover: cover = s
		elif kind == 'cid': cid_cands.append(s)
		elif kind == 'title': title_cands.append(s)
	if (not cover or not cid_cands) and nested:
		for nb in nested[:8]:
			try:
				for nfn, nwt, nv in _YspPB(nb).read():
					if nwt != 2 or not isinstance(nv, (bytes, bytearray)):
						continue
					ns = _ysp_s(nv)
					if not ns or sum(1 for c in ns if ord(c) < 32) > 0:
						continue
					kind, ns = take(ns)
					if kind == 'cover' and not cover: cover = ns
					elif kind == 'cid': cid_cands.append(ns)
			except Exception:
				continue
	title = title_cands[0] if title_cands else ''
	cid = ''
	for c in sorted(cid_cands, key=lambda x: (x.isdigit(), -len(x))):
		cid = c; break
	if not cid and cover:
		mm = re.search(r'/(?:columnPic|normalPic)[^"\s]*?/(\d{4,8})/', cover)
		if mm: cid = mm.group(1)
	if not title or not cid:
		return None
	return (title, cid, cover, _ysp_remarks(d), '')

def _ysp_pb_records(buf):
	rec = []
	i = 0
	n = len(buf)
	def rd(pos):
		v = 0; sh = 0
		while pos < n:
			x = buf[pos]; pos += 1
			v |= (x & 0x7f) << sh; sh += 7
			if not (x & 0x80): return v, pos
			if sh > 63: return None, pos
		return None, pos
	while i < n - 1:
		tag, j = rd(i)
		if tag is None or tag == 0:
			i += 1; continue
		f, w = tag >> 3, tag & 7
		if f == 0 or f > 100 or w not in (0, 2):
			i += 1; continue
		if w == 0:
			v, k = rd(j)
			if v is None: i += 1; continue
			rec.append((i, f, 0, v)); i = k
		else:
			ln, k = rd(j)
			if ln is None or ln < 1 or ln > 2000 or k + ln > n:
				i += 1; continue
			raw = buf[k:k+ln]
			txt = _ysp_s(raw)
			if any(ord(c) < 9 or (13 < ord(c) < 32) for c in txt):
				i += 1; continue
			rec.append((i, f, 2, txt)); i = k + ln
	return rec

def _ysp_library_items(rawb):
	rec = _ysp_pb_records(rawb)
	urls = []
	for m2 in re.finditer(rb'https?://[^\s\x00-\x1f\r\n]+', rawb):
		u = m2.group().decode('utf-8', 'ignore').rstrip('\x00')
		if 'jietufengmian' in u or '/columnPic/' in u or '/normalPic/' in u:
			u = re.sub(r'(format/(?:webp|jpg|png|jpeg))[^?&=/\s]*$', r'\1', u)
			urls.append(u)
	items, seen = [], set()
	for idx, (off, f, w, v) in enumerate(rec):
		if w != 2 or not isinstance(v, str):
			continue
		if not re.fullmatch(r'\d{4,8}', v):
			continue
		lid = v
		if lid in seen:
			continue
		title, blocked = '', False
		for _, ff, ww, vv in rec[idx+1: idx+9]:
			if ww != 2 or not isinstance(vv, str):
				continue
			t = vv.strip()
			if not t or len(t) > 40 or not re.search(r'[\u4e00-\u9fff]', t):
				continue
			if t in _YSP_CFG_TITLE or t in _YSP_TABS:
				blocked = True
				break
			title = t
			break
		if blocked or not title:
			continue
		cover = ''
		for u in urls:
			if ('/' + lid + '/') in u or ('_' + lid + '.') in u:
				cover = u; break
		if not cover and urls:
			cover = urls[0]
		remark = ''
		for _, ff, ww, vv in rec[idx+1: idx+12]:
			if ww == 2 and isinstance(vv, str):
				mm = re.search(r'\d{4}[/-]\d{1,2}[/-]\d{1,2}期?|更新至\s*\d+\s*集|\d+\s*集全', vv)
				if mm: remark = mm.group(0); break
		seen.add(lid)
		items.append((title, lid, cover, remark, ''))
	return items

def _ysp_program_items(rawb):
	items, seen = [], set()
	rejected = [0]
	def add(fields):
		it = _ysp_item_from_fields(fields)
		if it and it[1] not in seen:
			seen.add(it[1]); items.append(it)
		elif not it:
			rejected[0] += 1
	try:
		top = _YspPB(rawb).read()
		for data_f in [v for f, wt, v in top if f == 2 and wt == 2]:
			for f, wt, v in _YspPB(data_f).read():
				if f == 3 and wt == 2:
					add(_YspPB(v).read())
	except Exception:
		pass
	if items:
		_ysp_diag('parse', 'known 结构命中 %d 条, 拒绝非节目层 %d' % (len(items), rejected[0]))
		return items, 'known'
	for depth, fields in _ysp_pb_walk(rawb):
		add(fields)
	if items and all(it[0] in _YSP_CFG_TITLE for it in items):
		_ysp_diag('parse', '整页结果疑似分类映射表, 全部丢弃 -> 继续走 library 容错扫描')
		items = []
	if items:
		_ysp_diag('parse', 'adaptive 命中 %d 条, 拒绝非节目层 %d' % (len(items), rejected[0]))
		return items, 'adaptive'
	lib = _ysp_library_items(rawb)
	if lib:
		_ysp_diag('parse', 'library 容错扫描命中 %d 条 (前两条=%s)' % (len(lib), lib[:2]))
		return lib, 'library'
	_ysp_diag('parse', '三路径均无节目: adaptive 拒绝 %d 层, library=0' % rejected[0])
	return [], 'none'

def _ysp_pb_total(rawb):
	best = 0
	for depth, fields in _ysp_pb_walk(rawb):
		if depth > 2:
			continue
		for fn, wt, v in fields:
			if wt == 0 and isinstance(v, int) and 24 <= v < 200000:
				best = max(best, v)
	return best

def _ysp_program_once(cfg, filterValue, page, size):
	import ssl
	tag, url, appid, referer, origin, ua, sig_domain, sig_appid = cfg
	token = _ysp_get_token(cfg)
	if not token:
		return [], 0, 'token'
	body = {"filterValue":filterValue, "page":page, "pageSizeT":size}
	pairs = ["%s=%s" % (k, urllib.parse.unquote(str(body[k]))) for k in sorted(body.keys())]
	ysp  = _hl.md5("&".join(pairs).encode()).hexdigest()
	_YSP_SEQID[0] += 1
	seq  = str(_YSP_SEQID[0])
	reqid = "999999" + _ysp_prs(10) + str(int(time.time()*1000))
	input_str = "%s-%s-%s-%s" % (ysp, _YSP_PGUID, seq, reqid)
	raw  = "%s;%s;%s;https:;%s;%s;" % (_YSP_PGUID, sig_domain, token, sig_appid, input_str)
	sign = _hl.md5(raw.encode()).hexdigest() + "-" + input_str
	hdr = {"Accept":"application/json, text/plain, */*","Content-Type":"application/json",
	       "yspappid":appid,"platform":"109","app-platform":"pc","app-version":"1.0.0",
	       "yspsdkinput":ysp,"yspsdksign":sign,"seqId":seq,"request-id":reqid,
	       "User-Agent":ua,"Referer":referer,"Origin":origin}
	if tag == 'm':
		hdr['Cookie'] = _YSP_PCOOKIE
	ctx = ssl._create_unverified_context()
	try:
		r = urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(), headers=hdr, method='POST'), timeout=20, context=ctx)
		rawb = r.read()
	except Exception as e:
		return [], 0, type(e).__name__
	items, how = _ysp_program_items(rawb)
	total = _ysp_pb_total(rawb)
	_ysp_diag('program', 'cfg=%s page=%s size=%s fv=%s bytes=%d parse=%s items=%d total=%s first=%s' %
	          (tag, page, size, filterValue, len(rawb), how, len(items), total, items[:1]))
	return items, total, ''

def _ysp_program(filterValue, page=1, size=24):
	items, total, err = [], 0, ''
	for cfg in _YSP_API_CFG:
		items, total, err = _ysp_program_once(cfg, filterValue, page, size)
		if items:
			_ysp_diag('cfg', '生效配置 = %s (%s)' % (cfg[0], cfg[1]))
			break
	if len(items) < size:
		start = (page - 1) * size + 1
		agg = list(items)
		seen = set(it[1] for it in items)
		for cfg in _YSP_API_CFG:
			for p in range(start, start + size):
				one, _, _ = _ysp_program_once(cfg, filterValue, p, 1)
				if not one:
					break
				for it in one:
					if it[1] not in seen:
						seen.add(it[1]); agg.append(it)
				if len(agg) >= size:
					break
			if agg:
				_ysp_diag('cfg', '生效配置 = %s (pageSizeT=1 逐条聚合)' % cfg[0])
				break
		items = agg
	if not items:
		_ysp_diag('program', '所有配置均无数据 fv=%s err=%s' % (filterValue, err))
	has_more = len(items) >= size
	if total > 0 and total <= page * size:
		has_more = False
	return items, has_more, total

def _ysp_title_to_vid(title):
	albs=_ysp_search(title)
	if not albs: return None
	cands=[a for a in albs if a["title"] and "快看" not in a["title"] and "星推荐" not in a["title"] and len(a["vids"])>=3]
	if not cands: cands=albs
	best=max(cands, key=lambda a: len(a["vids"]))
	if not best["vids"]: return None
	return best["vids"][0]["vid"]

def _ysp_best_album(title):
	base = title.strip()
	main = base.split(' ')[0].strip() if ' ' in base else base
	search_terms = [base]
	if main and main != base:
		search_terms.append(main)
	albs = []
	for t in search_terms:
		try:
			r = _ysp_search(t, size=30)
			if r:
				albs.extend(r)
		except Exception:
			pass
	if main != base and albs:
		try:
			main_albs = _ysp_search(main, size=30)
			if main_albs:
				albs = main_albs
		except Exception:
			pass
	if not albs:
		return None
	cands = [a for a in albs if a["title"] and "快看" not in a["title"] and "星推荐" not in a["title"] and len(a["vids"]) >= 2]
	if not cands:
		return None
	if not cands:
		return None
	def _score(a):
		t = (a["title"] or "").strip()
		nvalid = len([v for v in a["vids"] if v["vid"] and v["ep"]])
		ntotal = len(a["vids"])
		for term in (base, main):
			if not term:
				continue
			if t == term:
				return (10, nvalid, ntotal)
			if t.startswith(term):
				return (8, nvalid, ntotal)
		return (0, nvalid, ntotal)
	best = max(cands, key=_score)
	if not best["vids"]:
		return None
	return best

def _ysp_fetch_state(url):
	import ssl
	ctx = ssl._create_unverified_context()
	hdr = {'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1'}
	try:
		req = urllib.request.Request(url, headers=hdr)
		raw = urllib.request.urlopen(req, timeout=15, context=ctx).read().decode('utf-8','replace')
	except Exception:
		return None
	idx = raw.find('__STATE_video__')
	if idx < 0:
		return None
	idx = raw.find('{', idx)
	if idx < 0:
		return None
	depth = 0
	for i in range(idx, len(raw)):
		if raw[i] == '{': depth += 1
		elif raw[i] == '}':
			depth -= 1
			if depth == 0:
				try: return json.loads(raw[idx:i+1])
				except Exception: return None
	return None

def _ysp_guid_to_vid(guid):
	import urllib.request, ssl, json, re
	try:
		vurl = 'https://api.cntv.cn/video/videoinfoByGuid?guid=%s&serviceId=tvcctv' % guid
		req = urllib.request.Request(vurl, headers={'User-Agent':'Mozilla/5.0'})
		ctx = ssl._create_unverified_context()
		v = json.loads(urllib.request.urlopen(req, timeout=15, context=ctx).read().decode('utf-8','replace'))
	except Exception:
		return None
	title = v.get('title','')
	if not title:
		return None
	date_m = re.search(r'(\d{8})', title)
	date = date_m.group(1) if date_m else ''
	core = re.sub(r'[《》]', '', title)
	core = re.sub(r'\d{8}', '', core).strip()
	colname = core.split(' ')[0] if core else core
	if not colname:
		return None
	seed = None
	try:
		seed = _ysp_title_to_vid(colname)
	except Exception:
		seed = None
	cl = []
	if seed:
		js = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&vid=%s' % seed)
		if js:
			pc = (js.get('payloads',{}) or {}).get('sharevideo',{}) or {}
			cl = pc.get('pastCover',{}) or {}
			cl = cl.get('coverList', []) or []
	match_cid = None
	def _card_date(it):
		fl = (((it.get('poster',{}) or {}).get('poster',{}) or {}).get('firstLine',{}) or {}).get('text','') or ''
		m2 = re.search(r'(\d{8})', fl)
		return m2.group(1) if m2 else ''
	for it in cl:
		cid = it.get('cid','')
		d = _card_date(it)
		if date and d == date:
			match_cid = cid
			break
	if not match_cid and date:
		cands = []
		for it in cl:
			d = _card_date(it)
			if d:
				try: cands.append((abs(int(d) - int(date)), it.get('cid','')))
				except Exception: pass
		if cands:
			cands.sort()
			if cands[0][0] <= 1:
				match_cid = cands[0][1]
	if match_cid:
		js2 = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&cid=%s' % match_cid)
		if js2:
			vid = (js2.get('payloads',{}) or {}).get('sharevideo',{}) or {}
			vid = vid.get('vid','')
			if vid:
				return vid
	if date:
		try:
			ep_alb = _ysp_album_vids_by_title(colname)
		except Exception:
			ep_alb = None
		if ep_alb:
			for t, vid in ep_alb:
				m = re.search(r'(\d{8})', str(t))
				if m and m.group(1) == date and vid:
					return vid
	if cl:
		for it in cl:
			fl = (((it.get('poster',{}) or {}).get('poster',{}) or {}).get('firstLine',{}) or {}).get('text','')
			if colname in re.sub(r'[《》]','', fl):
				cid = it.get('cid','')
				js2 = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&cid=%s' % cid)
				if js2:
					vid = ((js2.get('payloads',{}) or {}).get('sharevideo',{}) or {}).get('vid','')
					if vid:
						return vid
				break
	try:
		albs = _ysp_search(colname, size=20)
	except Exception:
		albs = []
	for a in albs:
		if a['vids'] and colname in re.sub(r'[《》]','', a['title']):
			return a['vids'][0]['vid']
	if not date:
		_ep_m = re.search(r'第\s*(\d+)\s*集', title)
		if _ep_m:
			_ep_no = int(_ep_m.group(1))
			try:
				_ep_alb = _ysp_album_vids_by_title(colname)
			except Exception:
				_ep_alb = None
			if _ep_alb:
				for _t, _v in _ep_alb:
					_tm = re.search(r'(\d+)', str(_t))
					if _tm and int(_tm.group(1)) == _ep_no and _v:
						return _v
				if 1 <= _ep_no <= len(_ep_alb):
					_v = _ep_alb[_ep_no-1][1]
					if _v:
						return _v
	return None

def _ysp_album_vids_by_title(title):
	variants = [title]
	for ch in ['《','》','个','的','了']:
		variants.append(title.replace(ch, ''))
	t2 = title
	for ch in ['《','》','个','的','了']:
		t2 = t2.replace(ch, '')
	variants.append(t2)
	seen = []
	for x in variants:
		if x not in seen:
			seen.append(x)
	for t in seen:
		try:
			albs = _ysp_search(t)
		except Exception:
			albs = []
		if not albs:
			continue
		cands = [a for a in albs if a["title"] and "快看" not in a["title"] and "星推荐" not in a["title"] and len(a["vids"]) >= 3]
		if not cands:
			cands = albs
		best = max(cands, key=lambda a: len(a["vids"]))
		if not best["vids"]:
			continue
		seed = best["vids"][0]["vid"]
		js = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&vid=%s' % seed)
		if not js:
			continue
		try:
			sv = js['payloads']['sharevideo']
			eps = sv.get('shareLongVideoRec', {}).get('episodes', {}).get('videoList', []) or []
		except Exception:
			continue
		ep_list = [(str(it.get('title') or '').strip(), it.get('vid')) for it in eps if it.get('vid')]
		if ep_list:
			return ep_list
		seed_title = (best.get('title') or title or '').strip()
		if seed and seed_title:
			return [(seed_title, seed)]
	return None

def _ysp_column_past_episodes(colname, max_items=36):
	import re
	seed = None
	try:
		seed = _ysp_title_to_vid(colname)
	except Exception:
		seed = None
	if not seed:
		return []
	cl = []
	try:
		js = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&vid=%s' % seed)
		if js:
			pc = (js.get('payloads',{}) or {}).get('sharevideo',{}) or {}
			cl = pc.get('pastCover',{}) or {}
			cl = cl.get('coverList', []) or []
	except Exception:
		cl = []
	if not cl:
		return []
	base = re.sub(r'[《》\s]','', colname)
	eps = []
	dup = set()
	for it in cl:
		cid = it.get('cid','')
		fl = (((it.get('poster',{}) or {}).get('poster',{}) or {}).get('firstLine',{}) or {}).get('text','') or ''
		if not cid:
			continue
		if base and base not in re.sub(r'[《》\s]','', fl):
			continue
		vid = None
		try:
			js2 = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&cid=%s' % cid)
			if js2:
				vid = ((js2.get('payloads',{}) or {}).get('sharevideo',{}) or {}).get('vid','')
		except Exception:
			vid = None
		if vid and vid not in dup:
			dup.add(vid)
			eps.append((fl.strip() or cid, vid))
	def _dk(it):
		m = re.search(r'(\d{8})', it[0])
		return m.group(1) if m else ''
	eps.sort(key=_dk, reverse=True)
	return eps[:max_items]

class Spider(Spider):
	def getName(self):
		return "中央电视台"
	def init(self,extend=""):
		global _YSP_DEBUG
		import os
		if (os.environ.get('YSP_DEBUG') == '1'
		    or 'debug' in str(extend).lower()):
			_YSP_DEBUG = True
		print("============{0}============".format(extend))
		if _YSP_DEBUG:
			print('[YSP] 诊断已开启: 将打印 program/playvinfo 响应结构; 排障后请去掉 extend 里的 debug')
		pass
	def destroy(self):
		pass
	def isVideoFormat(self,url):
		pass
	def manualVideoCheck(self):
		pass
	def homeContent(self,filter):
		result = {}
		result['class'] = [{'type_name': t, 'type_id': t} for t in _YSP_TABS]
		if(filter):
			result['filters'] = self.config['filter']
		result['list'] = self._ysp_home_recommend()
		return result
	_YSP_HOME_CACHE = {"list": None, "ts": 0}
	def _ysp_home_recommend(self):
		now = time.time()
		cache = self._YSP_HOME_CACHE
		if cache["list"] and now - cache["ts"] < 300:
			return list(cache["list"])
		try:
			r = self.categoryContent('电视栏目', '1', True, {'datapa-sort': '最新'})
			rows = list(r.get('list') or [])
		except Exception:
			rows = []
		if rows:
			cache["list"] = rows
			cache["ts"] = now
		elif cache["list"]:
			_ysp_diag('home', '本次取数为空, 沿用上次缓存避免首页空白')
			return list(cache["list"])
		_ysp_diag('home', '更新推荐 复用电视栏目 pg1, 得到 %d 条' % len(rows))
		return rows
	def homeVideoContent(self):
		return {'list': self._ysp_home_recommend(), 'title': '更新推荐'}
	def _ysp_library_meta(self):
		if not hasattr(self, '_ysp_lib_cache'):
			self._ysp_lib_cache = {}
		missing = [r for r in _YSP_COLUMNS if r[0] not in self._ysp_lib_cache]
		if missing:
			from concurrent.futures import ThreadPoolExecutor
			def fetch(row):
				lid = row[0]
				try:
					js = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&lid=%s' % lid)
					cl = ((((js or {}).get('payloads',{}) or {}).get('sharevideo',{}) or {})
					      .get('pastCover',{}) or {}).get('coverList',[]) or []
					if cl:
						pp = ((cl[0].get('poster',{}) or {}).get('poster',{}) or {})
						cover = (pp.get('imageUrl') or '').split('/1080?')[0]
						fl = str((pp.get('firstLine',{}) or {}).get('text') or '').strip()
						date = _ysp_date_issue(fl)
						return (lid, (cover, date))
				except Exception:
					pass
				return (lid, ('', ''))
			with ThreadPoolExecutor(max_workers=10) as ex:
				for lid, meta in ex.map(fetch, missing):
					self._ysp_lib_cache[lid] = meta
			self._ysp_cov_cache = {k: v[0] for k, v in self._ysp_lib_cache.items()}
		return self._ysp_lib_cache

	def _ysp_library_content(self, pg, extend):
		meta = self._ysp_library_meta()
		cat = _ysp_extval(extend, 'datafl-sc')
		sort = _ysp_extval(extend, 'datapa-sort')
		if cat not in _YSP_LIBRARY_ITYPE_ORDER:
			cat = _YSP_COLUMN_ALL
		rows = list(_YSP_COLUMNS)
		if cat != _YSP_COLUMN_ALL:
			rows = [r for r in rows if _YSP_LIB_ITYPE.get(r[0]) == cat]
		if sort == '最热':
			rows.sort(key=lambda r: meta.get(r[0], ('', ''))[1], reverse=True)
		SIZE = 24
		p = int(pg) if str(pg).isdigit() and int(pg) > 0 else 1
		chunk = rows[(p - 1) * SIZE: p * SIZE]
		videos = []
		for lid, name, cid, _ in chunk:
			cover, date = meta.get(lid, ('', ''))
			videos.append({
				'vod_id': 'library~~~%s~~~%s' % (lid, cid),
				'vod_name': self._strip_title_marks(name),
				'vod_pic': cover,
				'vod_remarks': date or ''
			})
		end = p * SIZE >= len(rows)
		return {
			'list': videos,
			'page': p,
			'pagecount': (p if end else 9999),
			'limit': SIZE,
			'total': len(rows)
		}

	def categoryContent(self,tid,pg,filter,extend):
		if not isinstance(extend, dict):
			try:
				extend = json.loads(extend) if isinstance(extend, str) and extend else {}
			except Exception:
				extend = {}
		tid = _YSP_TAB_ALIASES.get(tid, tid)
		if tid not in _YSP_TABS:
			tid = '电视栏目'
		_pg = int(pg) if str(pg).isdigit() and int(pg) > 0 else 1
		_pcid = _YSP_PROG_CID.get(tid, '')
		if not _pcid:
			return {'list': [], 'page': _pg, 'pagecount': _pg, 'limit': 24, 'total': 0}
		_SIZE = 24
		_fv = _ysp_fv_candidates(_pcid, tid, extend)[0]
		_progs, _has_more, _total = _ysp_program(_fv, page=_pg, size=_SIZE)
		if not _progs:
			_ysp_diag('fallback', 'program 接口无数据 fv=%s, 启用离线清单兜底' % _fv)
			return self._ysp_library_content(_pg, extend)
		videos = []
		for _title, _cid, _cover, _rem, _brief in _progs:
			_vod_id = "prog~~~%s~~~%s~~~%s" % (_cid, _title, _cover)
			if tid == '电视栏目':
				_lid = str(_cid)
				if not re.fullmatch(r'\d{4,8}', _lid):
					for _k, _v in _YSP_COLUMNS_MAP.items():
						if _v[0] == _title:
							_lid = _k
							break
				if re.fullmatch(r'\d{4,8}', _lid):
					_row = _YSP_COLUMNS_MAP.get(_lid)
					_realcid = _row[1] if _row else _lid
					_vod_id = 'library~~~%s~~~%s' % (_lid, _realcid)
			videos.append({
				"vod_id": _vod_id,
				"vod_name": self._strip_title_marks(_title),
				"vod_pic": _cover,
				"vod_remarks": _rem
			})
		return {
			'list': videos,
			'page': _pg,
			'pagecount': (9999 if _has_more else _pg),
			'limit': _SIZE,
			'total': _total or (_pg * _SIZE + (1 if _has_more else 0))
		}
	def detailContent(self,array):
		result={}
		_raw0 = array[0]
		if isinstance(_raw0, str) and _raw0.startswith('library~~~'):
			_parts = _raw0.split('~~~')
			_lid = _parts[1] if len(_parts) > 1 else ''
			_cid = _parts[2] if len(_parts) > 2 else ''
			_row = _YSP_COLUMNS_MAP.get(_lid)
			tid = '电视栏目'
			title = self._strip_title_marks(_row[0]) if _row else ''
			logo = (self._ysp_cov_cache or {}).get(_lid, '') if hasattr(self, '_ysp_cov_cache') else ''
			id = 'library~~~%s~~~%s' % (_lid, _cid)
			vod_year = ''
			actors = ''
			brief = _row[2] if _row else ''
			lastVideo = ''
			_is_library = True
		elif isinstance(_raw0, str) and _raw0.startswith('prog~~~'):
			_parts = _raw0.split('~~~')
			_pcid = _parts[1] if len(_parts) > 1 else ''
			_pname = _parts[2] if len(_parts) > 2 else ''
			_pcover = _parts[3] if len(_parts) > 3 else ''
			tid = '电视剧'
			title = self._strip_title_marks(_pname)
			logo = _pcover
			id = _pcid
			vod_year = ''
			actors = ''
			brief = ''
			lastVideo = ''
			_is_prog = True
		else:
			aid = _raw0.split('###')
			tid = aid[0] if len(aid) > 0 else ''
			logo = aid[3] if len(aid) > 3 else ''
			lastVideo = aid[2] if len(aid) > 2 else ''
			title = aid[1] if len(aid) > 1 else ''
			title = self._strip_title_marks(title)
			if tid and title and title.startswith(tid) and title != tid:
				_rest = title[len(tid):].strip()
				if _rest:
					title = _rest
			id = aid[4] if len(aid) > 4 else ''
			vod_year = aid[5] if len(aid) > 5 else ''
			actors = aid[6] if len(aid) > 6 else ''
			brief = aid[7] if len(aid) > 7 else ''
		fromId='CCTV'
		Url=''
		if tid=="电视栏目" and not locals().get('_is_library'):
			try:
				lastUrl = 'https://api.cntv.cn/video/videoinfoByGuid?guid={0}&serviceId=tvcctv'.format(id)
				htmlTxt = self.webReadFile(urlStr=lastUrl,header=self.header)
				_j = json.loads(htmlTxt)
				topicId = _j.get('ctid')
				if topicId:
					Url = "https://api.cntv.cn/NewVideo/getVideoListByColumn?id={0}&d=&p=1&n=100&sort=desc&mode=0&serviceId=tvcctv&t=json".format(topicId)
					htmlTxt = self.webReadFile(urlStr=Url,header=self.header)
			except Exception:
				pass
		else:
			Url='https://api.cntv.cn/NewVideo/getVideoListByAlbumIdNew?id={0}&serviceId=tvcctv&p=1&n=100&mode=0&pub=1'.format(id)
		jRoot = ''
		videoList = []
		fromId2 = None
		try:
			if locals().get('_is_prog'):
				videoList=[]
				fromId2='央视频'
				_seen=set()
				_sv={}
				try:
					_js=_ysp_fetch_state('https://m.yangshipin.cn/video?type=0&cid=%s'%id)
					if _js:
						_sv=(_js.get('payloads',{}) or {}).get('sharevideo',{}) or {}
				except Exception:
					_sv={}
				try:
					_eps=((_sv.get('shareLongVideoRec',{}) or {}).get('episodes',{}) or {}).get('videoList',[]) or []
					for _it in _eps:
						_vid=_it.get('vid')
						_tt=str(_it.get('title') or '').strip()
						if _vid and _vid not in _seen:
							_seen.add(_vid)
							if not _tt or not _tt.startswith('第'):
								_tt='第%d集'%len(_seen)
							videoList.append('%s$%s'%(_tt,_vid))
				except Exception:
					pass
				if not videoList:
					try:
						_cl=((_sv.get('pastCover',{}) or {}).get('coverList',[]) or [])
						for _it in _cl:
							_cid=_it.get('cid')
							_t=str((((_it.get('poster') or {}).get('poster') or {}).get('firstLine') or {}).get('text') or '').strip()
							if not _t: _t=str(_it.get('num') or '')
							if _cid and _cid not in _seen:
								_seen.add(_cid)
								videoList.append('%s$~~~%s'%(_t or _cid, _cid))
					except Exception:
						pass
				if not videoList:
					try:
						_aa=_ysp_best_album(title)
					except Exception:
						_aa=None
					if _aa and _aa.get('vids'):
						_epi=0
						for _e,_v in _aa['vids']:
							_vid=_v.get('vid')
							if not _vid: continue
							_epi+=1
							_en=str(_e).strip() if _e else ''
							if not _en or not _en.startswith('第'):
								_en='第%d集'%_epi
							if _vid not in _seen:
								_seen.add(_vid)
								videoList.append('%s$%s'%(_en,_vid))
				if not videoList:
					_top_vid = _sv.get('vid','')
					if _top_vid and _top_vid not in _seen:
						_tt2 = str(_sv.get('title') or '').strip() or title
						_seen.add(_top_vid)
						videoList.append('%s$%s'%(_tt2,_top_vid))
			elif tid=="搜索":
				fromId='中央台'
				_m = None
				try:
					_ph = self.webReadFile(urlStr=lastVideo, header=self.header)
					_m = re.search(r'var\sguid\s*=\s*"([0-9a-f]{32})"', _ph) or \
					     re.search(r'([0-9a-f]{32})', _ph)
				except Exception:
					_m = None
				if _m:
					videoList=[title+"$"+_m.group(1)]
				else:
					videoList=[title+"$"+lastVideo]
			else:
				if tid=="电视栏目":
					videoList=[]
					fromId2='央视频'
					_seen=set()
					_lid=None
					_mm=re.match(r'library~~~(\d+)~~~', str(id)) or re.match(r'^(\d+)$', str(id))
					if _mm: _lid=_mm.group(1)
					if _lid:
						try:
							_js=_ysp_fetch_state('https://m.yangshipin.cn/video?type=0&lid=%s'%_lid)
							if _js:
								_sv=(_js.get('payloads',{}) or {}).get('sharevideo',{}) or {}
								_cl=((_sv.get('pastCover',{}) or {}).get('coverList',[]) or [])
								for _it in _cl:
									_cid=_it.get('cid')
									_t=''
									try:
										_t=str((((_it.get('poster') or {}).get('poster') or {}).get('firstLine') or {}).get('text') or '').strip()
									except Exception:
										_t=''
									if not _t: _t=str(_it.get('num') or '')
									if _cid and _t and _cid not in _seen:
										_seen.add(_cid)
										videoList.append('%s$~~~%s'%(_t,_cid))
						except Exception:
							videoList=[]
					if not videoList:
						try:
							_past = _ysp_column_past_episodes(title)
						except Exception:
							_past = []
						if _past:
							_seen=set()
							for _t,_v in _past:
								if _v and _v not in _seen:
									_seen.add(_v)
									videoList.append("%s$%s"%(_t,_v))
					if not videoList:
						try:
							_albs = _ysp_search(title) or []
							_base = re.sub(r'[《》\s]','', title)
							_seen=set()
							for _a in _albs:
								_t=str(_a.get('title') or '').strip()
								_vids=_a.get('vids') or []
								if not _vids: continue
								_tt=re.sub(r'[《》\s]','', _t)
								if not _base or _base not in _tt:
									continue
								_is_bare = (len(_vids)>1) and (_tt==_base or not re.search(r'\d{6,8}|第\d+集|：|:',_t))
								if _is_bare:
									_ep_list=[]
									_seed=_vids[0].get('vid')
									if _seed:
										try:
											_st=_ysp_fetch_state('https://m.yangshipin.cn/video?type=0&vid=%s'%_seed)
											_sv=_st['payloads']['sharevideo']
											_eps=_sv.get('shareLongVideoRec',{}).get('episodes',{}).get('videoList',[]) or []
											_ep_list=[(str(it.get('title') or '').strip(), it.get('vid')) for it in _eps if it.get('vid')]
										except Exception:
											_ep_list=[]
									if _ep_list:
										for _et,_ev in _ep_list:
											if _ev and _ev not in _seen:
												_seen.add(_ev)
												videoList.append("%s$%s"%(_et,_ev))
										continue
								for _vv in _vids:
									_vid=_vv.get('vid')
									if _vid and _vid not in _seen:
										_seen.add(_vid)
										videoList.append("%s$%s"%(_t,_vid))
						except Exception:
							videoList=[]
				_app_album = None
				if tid in ("电视剧","动画片","纪录片","特别节目"):
					try:
						_app_album = _ysp_best_album(title)
					except Exception:
						_app_album = None
				if _app_album and _app_album.get('vids'):
					vids = [(item.get('ep'), item.get('vid')) for item in _app_album['vids'] if item.get('vid')]
					if vids:
						videoList = []
						_epi = 0
						for _e,_v in vids:
							_epi += 1
							_en = str(_e).strip() if _e else ''
							if not _en or not _en.startswith('第'):
								_en = '第%d集' % _epi
							videoList.append("%s$%s" % (_en, _v))
						fromId2 = '央视频'
				if not videoList:
					htmlTxt=self.webReadFile(urlStr=Url,header=self.header)
					jRoot = json.loads(htmlTxt)
					data=jRoot['data']
					jsonList=data['list']
					videoList=self.get_EpisodesList(jsonList=jsonList, map_to_vid=True, lazy=True)
					if len(videoList)<1:
						htmlTxt=self.webReadFile(urlStr=lastVideo,header=self.header)
						if tid=="电视剧" or tid=="纪录片":
							patternTxt=r"'title':\s*'(?P<title>.+?)',\n{0,1}\s*'brief':\s*'(.+?)',\n{0,1}\s*'img':\s*'(.+?)',\n{0,1}\s*'url':\s*'(?P<url>.+?)'"
						elif tid=="特别节目":
							patternTxt=r'class="tp1"><a\s*href="(?P<url>https://.+?)"\s*target="_blank"\s*title="(?P<title>.+?)"></a></div>'
						elif tid=="动画片":
							patternTxt=r"'title':\s*'(?P<title>.+?)',\n{0,1}\s*'img':\s*'(.+?)',\n{0,1}\s*'brief':\s*'(.+?)',\n{0,1}\s*'url':\s*'(?P<url>.+?)'"
						elif tid=="电视栏目":
							patternTxt=r'href="(?P<url>.+?)" target="_blank" alt="(?P<title>.+?)" title=".+?">'
						videoList=self.get_EpisodesList_re(htmlTxt=htmlTxt,patternTxt=patternTxt)
						fromId='央视'
		except:
			pass
		if fromId2:
			fromId = fromId2
		if len(videoList) == 0:
			return {}
		vod = {
			"vod_id":array[0],
			"vod_name":title,
			"vod_pic":logo,
			"type_name":tid,
			"vod_year":vod_year,
			"vod_area":"",
			"vod_remarks":'',
			"vod_actor":actors,
			"vod_director":'',
			"vod_content":brief
		}
		vod['vod_play_from'] = fromId
		if fromId2 == '央视频' and videoList:
			import time as _t
			_vip_map = {}
			_candidates = []
			_ep_name = {}
			for _item in videoList:
				if '$' not in _item:
					continue
				_en, _v = _item.split('$', 1)
				_v = _v.strip()
				if not _v or _v.startswith('~~~') or not re.match(r'^[a-z]\d{4,}', _v):
					continue
				_candidates.append(_v)
				_ep_name[_v] = _en
			_found_vip = False
			_dl = time.time() if 'time' in dir() else _t.time()
			_ttl = 5.5
			for _v in _candidates:
				if _found_vip:
					_vip_map[_v] = True
					continue
				if _t.time() - _dl > _ttl:
					break
				try:
					_vip_map[_v] = self._ysp_is_vip(_v)
				except Exception:
					_vip_map[_v] = None
				if _vip_map[_v] is True:
					_found_vip = True
			_new_list = []
			for _item in videoList:
				if '$' not in _item:
					_new_list.append(_item); continue
				_en, _v = _item.split('$', 1)
				_v = _v.strip()
				if _v in _vip_map and _vip_map[_v] is True:
					_new_list.append("%s[VIP]$%s" % (_en, _v))
				else:
					_new_list.append(_item)
			videoList = _new_list
		vod['vod_play_url'] = "#".join(videoList)
		result = {
			'list':[
				vod
			]
		}
		return result
	def searchContent(self,key,quick,pg='1'):
		return self.searchContentPage(key, quick, pg or '1')
	def searchContentPage(self, key, quick, page):
		videos=[]
		try:
			_base = str(key).strip()
			if not _base:
				return {'list': videos}
			_albs = _ysp_search(_base, size=30) or []
			_seen=set()
			for _a in _albs:
				_cid=_a.get('cid') or ''
				_t=str(_a.get('title') or '').strip()
				if not _cid or not _t or _cid in _seen:
					continue
				_seen.add(_cid)
				_t = self._strip_title_marks(_t)
				_cov = _a.get('cover') or ''
				videos.append({
					"vod_id": "prog~~~%s~~~%s~~~%s" % (_cid, _t, _cov),
					"vod_name": _t,
					"vod_pic": _cov,
					"vod_remarks": '',
				})
		except Exception:
			videos=[]
		result = {
			'list':videos
		}
		return result
	def playerContent(self,flag,id,vipFlags):
		result = {}
		url=''
		parse=0
		headers = {
			'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 9_1 like Mac OS X) AppleWebKit/601.1.46 (KHTML, like Gecko) Version/9.0 Mobile/13B143 Safari/601.1'
		}
		if isinstance(flag, str) and flag.startswith('央视频'):
			_cid_failed = False
			try:
				_iphone = {
					'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1',
					'Referer':'https://v.yangshipin.cn/'
				}
				_play_id = id
				if isinstance(_play_id, str) and _play_id.startswith('~~~'):
					_cid = _play_id[3:]
					_real = _YSP_CID_VID_CACHE.get(_cid)
					if not _real:
						for _attempt in range(3):
							try:
								_js = _ysp_fetch_state('https://m.yangshipin.cn/video?type=0&cid=%s' % _cid)
								if _js:
									_real = ((_js.get('payloads',{}) or {}).get('sharevideo',{}) or {}).get('vid','')
							except Exception:
								_real = None
							if _real:
								break
						if _real:
							_YSP_CID_VID_CACHE[_cid] = _real
							_ysp_diag('detail', 'cid=%s -> vid=%s 已缓存' % (_cid, _real))
						else:
							_ysp_diag('detail', '★cid=%s 解析真实 vid 失败(3次), 本次不取流' % _cid)
					if _real:
						_play_id = _real
					else:
						_play_id = None
						_cid_failed = True
				try:
					cand = self.get_ysp_mp4(vid=_play_id) if _play_id else None
				except Exception:
					cand = None
				if cand and cand.startswith('http'):
					headers = _iphone
					url = cand
					result["format"] = 'video/mp4'
			except Exception:
				pass
			if not url:
				if _cid_failed:
					url = "【取流失败】未能解析该期次的播放地址，请返回重进或稍后重试"
				else:
					url = "【VIP】该剧为央视频付费内容，请登录央视频官方APP/VIP账号观看"
				result["format"] = ''
		elif re.search(r'^[0-9a-f]{32}$', id):
			try:
				_iphone = {
					'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1',
					'Referer':'https://v.yangshipin.cn/'
				}
				_ysp_vid = _ysp_guid_to_vid(id)
				if _ysp_vid:
					cand = self.get_ysp_mp4(vid=_ysp_vid)
					if cand and cand.startswith('http'):
						headers = _iphone
						url = cand
						result["format"] = 'video/mp4'
			except Exception:
				pass
		result["parse"] = parse
		result["playUrl"] = ''
		result["url"] = url
		result["header"] =headers
		return result
	config = {
	"player": {},
	"filter": _ysp_filters_config(),
	"_deprecated_filters": {
	"电视剧":[{"key":"datafl-sc","name":"类型","value":[{"n":"历史","v":"历史"},{"n":"军事","v":"军事"},{"n":"武侠","v":"武侠"},{"n":"偶像","v":"偶像"},{"n":"爱情","v":"爱情"},{"n":"刑侦","v":"刑侦"},{"n":"古装","v":"古装"},{"n":"喜剧","v":"喜剧"},{"n":"奇幻","v":"奇幻"},{"n":"家庭","v":"家庭"},{"n":"悬疑","v":"悬疑"},{"n":"战争","v":"战争"},{"n":"剧情","v":"剧情"},{"n":"青春","v":"青春"},{"n":"神话","v":"神话"},{"n":"都市","v":"都市"},{"n":"农村","v":"农村"},{"n":"更多","v":"更多"}]}, {"key":"datadq-area","name":"地区","value":[{"n":"中国大陆","v":"中国大陆"},{"n":"中国香港","v":"中国香港"},{"n":"中国台湾","v":"中国台湾"},{"n":"美国","v":"美国"},{"n":"英国","v":"英国"},{"n":"泰国","v":"泰国"}]}, {"key":"datanf-year","name":"年份","value":[{"n":"2026","v":"2026"},{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"2016","v":"2016"},{"n":"2015","v":"2015"},{"n":"2014","v":"2014"},{"n":"2013","v":"2013"},{"n":"2012","v":"2012"},{"n":"2011","v":"2011"},{"n":"2010","v":"2010"},{"n":"2009","v":"2009"},{"n":"2008","v":"2008"},{"n":"2007","v":"2007"},{"n":"2006","v":"2006"},{"n":"2005","v":"2005"},{"n":"更早","v":"更早"}]}],
	"动画片":[{"key":"datafl-sc","name":"类型","value":[{"n":"益智","v":"益智"},{"n":"冒险","v":"冒险"},{"n":"合家欢","v":"合家欢"},{"n":"竞技","v":"竞技"},{"n":"少年","v":"少年"},{"n":"真人","v":"真人"},{"n":"魔幻科幻","v":"魔幻科幻"},{"n":"战斗","v":"战斗"},{"n":"儿童故事","v":"儿童故事"},{"n":"更多","v":"更多"}]}, {"key":"datadq-area","name":"地区","value":[{"n":"中国大陆","v":"中国大陆"},{"n":"美国","v":"美国"},{"n":"日本","v":"日本"},{"n":"英国","v":"英国"},{"n":"欧美","v":"欧美"}]}],
	"纪录片":[{"key":"datafl-sc","name":"类型","value":[{"n":"文史","v":"文史"},{"n":"自然","v":"自然"},{"n":"美食","v":"美食"},{"n":"军事","v":"军事"},{"n":"科技","v":"科技"},{"n":"体育","v":"体育"},{"n":"健康","v":"健康"},{"n":"农业","v":"农业"},{"n":"旅游","v":"旅游"},{"n":"社会","v":"社会"},{"n":"更多","v":"更多"}]}, {"key":"datadq-area","name":"地区","value":[{"n":"中国大陆","v":"中国大陆"},{"n":"美国","v":"美国"},{"n":"日本","v":"日本"},{"n":"韩国","v":"韩国"},{"n":"英国","v":"英国"}]}, {"key":"datanf-year","name":"年份","value":[{"n":"2026","v":"2026"},{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"2016","v":"2016"},{"n":"2015","v":"2015"},{"n":"2014","v":"2014"},{"n":"2013","v":"2013"},{"n":"2012","v":"2012"},{"n":"2011","v":"2011"},{"n":"2010","v":"2010"},{"n":"2009","v":"2009"},{"n":"2008","v":"2008"},{"n":"2007","v":"2007"},{"n":"2006","v":"2006"},{"n":"2005","v":"2005"},{"n":"更早","v":"更早"}]}],
	"特别节目":[{"key":"datafl-sc","name":"类型","value":[{"n":"综艺","v":"综艺"},{"n":"资讯","v":"资讯"},{"n":"文史","v":"文史"},{"n":"教育","v":"教育"},{"n":"体育","v":"体育"},{"n":"社会","v":"社会"},{"n":"法治","v":"法治"},{"n":"自然","v":"自然"},{"n":"更多","v":"更多"}]}, {"key":"datadq-area","name":"地区","value":[{"n":"中国大陆","v":"中国大陆"},{"n":"其他","v":"其他"}]}],
	"电影":[{"key":"datafl-sc","name":"类型","value":[{"n":"传记","v":"传记"},{"n":"伦理","v":"伦理"},{"n":"冒险","v":"冒险"},{"n":"武侠","v":"武侠"},{"n":"动作","v":"动作"},{"n":"爱情","v":"爱情"},{"n":"历史","v":"历史"},{"n":"喜剧","v":"喜剧"},{"n":"奇幻","v":"奇幻"},{"n":"战争","v":"战争"},{"n":"恐怖","v":"恐怖"},{"n":"悬疑","v":"悬疑"},{"n":"科幻","v":"科幻"},{"n":"犯罪","v":"犯罪"},{"n":"动画","v":"动画"},{"n":"励志","v":"励志"},{"n":"剧情","v":"剧情"},{"n":"更多","v":"更多"}]}, {"key":"datadq-area","name":"地区","value":[{"n":"中国大陆","v":"中国大陆"},{"n":"美国","v":"美国"},{"n":"中国香港","v":"中国香港"},{"n":"日本","v":"日本"},{"n":"英国","v":"英国"},{"n":"泰国","v":"泰国"},{"n":"印度","v":"印度"}]}, {"key":"datanf-year","name":"年份","value":[{"n":"2026","v":"2026"},{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"2016","v":"2016"},{"n":"2015","v":"2015"},{"n":"2014","v":"2014"},{"n":"2013","v":"2013"},{"n":"2012","v":"2012"},{"n":"2011","v":"2011"},{"n":"2010","v":"2010"},{"n":"2009","v":"2009"},{"n":"2008","v":"2008"},{"n":"2007","v":"2007"},{"n":"2006","v":"2006"},{"n":"2005","v":"2005"},{"n":"更早","v":"更早"}]}],
	"_legacy":[{"key":"cid","name":"频道","value":[{"n":"全部","v":""},{"n":"CCTV-1综合","v":"EPGC1386744804340101"},{"n":"CCTV-2财经","v":"EPGC1386744804340102"},{"n":"CCTV-3综艺","v":"EPGC1386744804340103"},{"n":"CCTV-4中文国际","v":"EPGC1386744804340104"},{"n":"CCTV-5体育","v":"EPGC1386744804340107"},{"n":"CCTV-6电影","v":"EPGC1386744804340108"},{"n":"CCTV-7国防军事","v":"EPGC1386744804340109"},{"n":"CCTV-8电视剧","v":"EPGC1386744804340110"},{"n":"CCTV-9纪录","v":"EPGC1386744804340112"},{"n":"CCTV-10科教","v":"EPGC1386744804340113"},{"n":"CCTV-11戏曲","v":"EPGC1386744804340114"},{"n":"CCTV-12社会与法","v":"EPGC1386744804340115"},{"n":"CCTV-13新闻","v":"EPGC1386744804340116"},{"n":"CCTV-14少儿","v":"EPGC1386744804340117"},{"n":"CCTV-15音乐","v":"EPGC1386744804340118"},{"n":"CCTV-16奥林匹克","v":"EPGC1634630207058998"},{"n":"CCTV-17农业农村","v":"EPGC1563932742616872"},{"n":"CCTV-5+体育赛事","v":"EPGC1468294755566101"}]},{"key":"fc","name":"分类","value":[{"n":"全部","v":""},{"n":"新闻","v":"新闻"},{"n":"体育","v":"体育"},{"n":"综艺","v":"综艺"},{"n":"健康","v":"健康"},{"n":"生活","v":"生活"},{"n":"科教","v":"科教"},{"n":"经济","v":"经济"},{"n":"农业","v":"农业"},{"n":"法治","v":"法治"},{"n":"军事","v":"军事"},{"n":"少儿","v":"少儿"},{"n":"动画","v":"动画"},{"n":"纪实","v":"纪实"},{"n":"戏曲","v":"戏曲"},{"n":"音乐","v":"音乐"},{"n":"影视","v":"影视"}]},{"key":"fl","name":"字母","value":[{"n":"全部","v":""},{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"}]},{"key":"year","name":"年份","value":[{"n":"全部","v":""},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"2016","v":"2016"},{"n":"2015","v":"2015"},{"n":"2014","v":"2014"},{"n":"2013","v":"2013"},{"n":"2012","v":"2012"},{"n":"2011","v":"2011"},{"n":"2010","v":"2010"},{"n":"2009","v":"2009"},{"n":"2008","v":"2008"},{"n":"2007","v":"2007"},{"n":"2006","v":"2006"},{"n":"2005","v":"2005"},{"n":"2004","v":"2004"},{"n":"2003","v":"2003"},{"n":"2002","v":"2002"},{"n":"2001","v":"2001"},{"n":"2000","v":"2000"}]},{"key":"month","name":"月份","value":[{"n":"全部","v":""},{"n":"12","v":"12"},{"n":"11","v":"11"},{"n":"10","v":"10"},{"n":"09","v":"09"},{"n":"08","v":"08"},{"n":"07","v":"07"},{"n":"06","v":"06"},{"n":"05","v":"05"},{"n":"04","v":"04"},{"n":"03","v":"03"},{"n":"02","v":"02"},{"n":"01","v":"01"}]}]
		}
	}
	header = {
		"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4606.54 Safari/537.36",
		"Host": "tv.cctv.com",
		"Referer": "https://tv.cctv.com/"
	}
		
	def localProxy(self,param):
		return [200, "video/MP2T", ""]
	def webReadFile(self,urlStr,header):
		html=''
		req=urllib.request.Request(url=urlStr)
		with  urllib.request.urlopen(req)  as response:
			html = response.read().decode('utf-8')
		return html
	def TestWebPage(self,urlStr,header):
		html=''
		req=urllib.request.Request(url=urlStr,method='HEAD')
		with  urllib.request.urlopen(req)  as response:
			html = response.getcode () 
		return html
	def get_RegexGetText(self,Text,RegexText,Index):
		returnTxt=""
		Regex=re.search(RegexText, Text, re.M|re.S)
		if Regex is None:
			returnTxt=""
		else:
			returnTxt=Regex.group(Index)
		return returnTxt
	def get_EpisodesList(self,jsonList,map_to_vid=False,lazy=False,enc=False):
		videos=[]
		for vod in jsonList:
			url = vod.get('guid','')
			title = vod.get('title','')
			if len(url) == 0:
				continue
			if map_to_vid and not lazy:
				try:
					v = _ysp_guid_to_vid(url)
					if v:
						url = v
				except Exception:
					pass
			title = self._strip_title_marks(title)
			title = self._clean_ep_title(title)
			if enc:
				videos.append(title+"$@@HD@@"+url)
			else:
				videos.append(title+"$"+url)
		return videos
	def get_EpisodesList_re(self,htmlTxt,patternTxt):
		ListRe=re.finditer(patternTxt, htmlTxt, re.M|re.S)
		videos=[]
		for vod in ListRe:
			url = vod.group('url')
			title =vod.group('title')
			if len(url) == 0:
				continue
			title = self._strip_title_marks(title)
			title = self._clean_ep_title(title)
			videos.append(title+"$"+url)
		return videos
	def _strip_title_marks(self, title):
		try:
			import re as _re
		except Exception:
			return title
		if not title:
			return title
		t = str(title).strip()
		t = t.replace('《', '').replace('》', '')
		t = _re.sub(r'^\s+|\s+$', '', t)
		return t or title
	def _clean_ep_title(self, title):
		try:
			import re as _re
		except Exception:
			return title
		if not title:
			return title
		t = str(title).strip()
		t = t.replace('《', '').replace('》', '')
		t = _re.sub(r'\s{2,}', ' ', t).strip()
		m = _re.search(r'第[0-9一二三四五六七八九十百千]+集', t)
		if m:
			return t[m.start():].strip()
		m = _re.search(r'\d{8}', t)
		if m:
			return t[m.start():].strip()
		m = _re.search(r'[0-9一二三四五六七八九十百千]+\s*集', t)
		if m:
			return m.group(0).strip()
		return t or title
	def get_lineList(self,Txt,mark,after):
		circuit=[]
		origin=Txt.find(mark)
		while origin>8:
			end=Txt.find(after,origin)
			circuit.append(Txt[origin:end])
			origin=Txt.find(mark,end)
		return circuit	
	def get_RegexGetTextLine(self,Text,RegexText,Index):
		returnTxt=[]
		pattern = re.compile(RegexText, re.M|re.S)
		ListRe=pattern.findall(Text)
		if len(ListRe)<1:
			return returnTxt
		for value in ListRe:
			returnTxt.append(value)	
		return returnTxt
	def removeHtml(self,txt):
		soup = re.compile(r'<[^>]+>',re.S)
		txt =soup.sub('', txt)
		return txt.replace("&nbsp;"," ")
	def get_list_search(self,html,tid):
		jRoot = json.loads(html)
		jsonList=jRoot['list']
		videos=[]
		for vod in jsonList:
			url = vod['urllink']
			title =self.removeHtml(txt=vod['title'])
			title = self._strip_title_marks(title)
			img=vod['imglink']
			id=vod['id']
			brief=vod['channel']
			year=vod['uploadtime']
			if len(url) == 0:
				continue
			guid="{0}###{1}###{2}###{3}###{4}###{5}###{6}###{7}".format(tid,title,url,img,id,year,'',brief)
			videos.append({
				"vod_id":guid,
				"vod_name":title,
				"vod_pic":img,
				"vod_remarks":year
			})
		return videos
		return videos
	def get_list1(self,html,tid):
		jRoot = json.loads(html)
		videos = []
		data=jRoot['response']
		if data is None:
			return []
		jsonList=data['docs']
		for vod in jsonList:
			id = vod['lastVIDE']['videoSharedCode']
			title =vod['column_name']
			title = self._strip_title_marks(title)
			url=vod['column_website']
			img=vod['column_logo']
			year=vod['column_playdate']
			brief=vod['column_brief']
			actors=''
			if len(url) == 0:
				continue
			guid="{0}###{1}###{2}###{3}###{4}###{5}###{6}###{7}".format(tid,title,url,img,id,year,actors,brief)
			videos.append({
				"vod_id":guid,
				"vod_name":title,
				"vod_pic":img,
				"vod_remarks":''
			})
		return videos
	def get_list(self,html,tid):
		jRoot = json.loads(html)
		videos = []
		data=jRoot['data']
		if data is None:
			return []
		jsonList=data['list']
		for vod in jsonList:
			url = vod['url']
			title =vod['title']
			title = self._strip_title_marks(title)
			if tid and title and title.startswith(tid) and title != tid:
				_rest = title[len(tid):].strip()
				if _rest:
					title = _rest
			img=vod['image']
			id=vod['id']
			try:
				brief=vod['brief']
			except:
				brief=''
			try:
				year=vod['year']
			except:
				year=''
			try:
				actors=vod['actors']
			except:
				actors=''
			if len(url) == 0:
				continue
			guid="{0}###{1}###{2}###{3}###{4}###{5}###{6}###{7}".format(tid,title,url,img,id,year,actors,brief)
			videos.append({
				"vod_id":guid,
				"vod_name":title,
				"vod_pic":img,
				"vod_remarks":''
			})
		return videos
	_SBOX = [
		0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
		0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
		0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
		0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
		0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
		0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
		0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
		0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
		0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
		0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
		0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
		0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
		0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
		0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
		0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
		0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
	]
	_RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36]
	def _gf_mul(self, a, b):
		r = 0
		for _ in range(8):
			if b & 1: r ^= a
			hi = a & 0x80
			a = (a << 1) & 0xff
			if hi: a ^= 0x1b
			b >>= 1
		return r
	def _expand_key(self, key):
		w = [[key[4*i+j] for j in range(4)] for i in range(4)]
		for i in range(4, 44):
			t = list(w[i-1])
			if i % 4 == 0:
				t = t[1:] + t[:1]
				t = [self._SBOX[b] for b in t]
				t[0] ^= self._RCON[i//4 - 1]
			w.append([w[i-4][j] ^ t[j] for j in range(4)])
		return w
	def _aes_encrypt_block(self, block, w):
		state = [[block[r + 4*c] for c in range(4)] for r in range(4)]
		def add(rnd):
			for c in range(4):
				for r in range(4):
					state[r][c] ^= w[4*rnd + c][r]
		add(0)
		for rnd in range(1, 10):
			for r in range(4):
				for c in range(4):
					state[r][c] = self._SBOX[state[r][c]]
			for r in range(1, 4):
				state[r] = state[r][r:] + state[r][:r]
			for c in range(4):
				s0, s1, s2, s3 = state[0][c], state[1][c], state[2][c], state[3][c]
				state[0][c] = self._gf_mul(2, s0) ^ self._gf_mul(3, s1) ^ s2 ^ s3
				state[1][c] = s0 ^ self._gf_mul(2, s1) ^ self._gf_mul(3, s2) ^ s3
				state[2][c] = s0 ^ s1 ^ self._gf_mul(2, s2) ^ self._gf_mul(3, s3)
				state[3][c] = self._gf_mul(3, s0) ^ s1 ^ s2 ^ self._gf_mul(2, s3)
			add(rnd)
		for r in range(4):
			for c in range(4):
				state[r][c] = self._SBOX[state[r][c]]
		for r in range(1, 4):
			state[r] = state[r][r:] + state[r][:r]
		add(10)
		return bytes(state[r][c] for c in range(4) for r in range(4))
	def _aes_cbc_encrypt(self, key, iv, plain):
		w = self._expand_key(key)
		padlen = 16 - (len(plain) % 16)
		plain = plain + bytes([padlen]) * padlen
		out = b""
		prev = iv
		for i in range(0, len(plain), 16):
			blk = bytes(plain[i + j] ^ prev[j] for j in range(16))
			enc = self._aes_encrypt_block(blk, w)
			out += enc
			prev = enc
		return out
	def _ysp_ckey(self, vid, ts, guid, sdtfrom='4330701'):
		Tt = '4E2918885FD98109869D14E0231A0BF4'
		At = '16B17E519DDD0CE5B79D7A63A4DD801C'
		sr = 'mg3c3b04ba'; appVer = '1.2.3'
		Un = 'https://www.yangshipin.c'
		Mn = 'node.js/24'
		zn = 'https://www.baidu.com/'
		Hn = 'undefined'; Bn = 'undefined'; Gn = 'Linux arm64'
		Fn = ('|' + vid + '|' + str(ts) + '|' + sr + '|' + appVer + '|' + guid + '|' + str(sdtfrom)
			+ '|' + Un + '|' + Mn + '|' + zn + '|' + Hn + '|' + Bn + '|' + Gn + '|')
		Yn = 0
		for ch in Fn:
			Yn = (Yn << 5) - Yn + ord(ch) & 0xFFFFFFFF
		Xn = '|' + str(Yn) + Fn
		key = bytes.fromhex(Tt)
		iv = bytes.fromhex(At)
		ct = self._aes_cbc_encrypt(key, iv, Xn.encode('utf-8'))
		return '--01' + ct.hex().upper()
	def get_ysp_mp4(self, vid):
		import ssl, urllib.request, time, json
		sdtfrom = '4330701'
		_UA_BASE = ('Mozilla/5.0 (iPhone; CPU iPhone OS %s like Mac OS X) '
			"AppleWebKit/605.1.15 (KHTML, like Gecko) Version/%s Mobile/15E148 Safari/604.1")
		FULL_HDRS = {
			'User-Agent': _UA_BASE % ('16_0','16.0'), 'Referer': 'https://v.yangshipin.cn/',
			'yspappid': '539073109', 'platform': '109', 'app-platform': 'm',
			'app-version': '1.0.0', 'Accept': '*/*', 'Accept-Language': 'zh-CN,zh;q=0.9',
			'Connection': 'keep-alive',
		}
		ctx = ssl._create_unverified_context()
		_YSF_DOMAINS = ['playvv.yangshipin.cn']

		_last_ts = [0]
		def _fresh_ts():
			ts = int(time.time())
			if ts <= _last_ts[0]:
				ts = _last_ts[0] + 1
			_last_ts[0] = ts
			return ts

		def _once(defn, domains, timeout):
			guid = _YSP_DEVICE_GUID
			_d = domains[0]
			for attempt in range(3):
				ts = _fresh_ts()
				ck = self._ysp_ckey(vid, ts, guid, sdtfrom)
				if len(ck) < 20:
					continue
				params = {
					'guid':guid,'platform':sdtfrom,'vid':vid,'defn':defn,'charge':'0','defaultfmt':'auto',
					'otype':'json','defnpayver':'1','appVer':'1.2.3','sphttps':'1','sphls':'1','spwm':'4',
					'defsrc':'2','encryptVer':'8.1','sdtfrom':sdtfrom,'cKey':ck
				}
				url = 'https://' + _d + '/playvinfo?' + urllib.parse.urlencode(params)
				req = urllib.request.Request(url, headers=FULL_HDRS)
				try:
					raw = urllib.request.urlopen(req, timeout=timeout, context=ctx).read().decode('utf-8', errors='replace')
				except Exception:
					continue
				t = raw.strip()
				if t.startswith('('): t = t[1:]
				if t.endswith(')'): t = t[:-1]
				t = t.strip().rstrip(';').strip()
				try:
					jo = json.loads(t)
				except Exception:
					continue
				payload, ep, fl_map = _ysp_play_payload(jo)
				if payload.get('exem', -1) not in (0, 2):
					_ysp_diag('playvinfo', 'defn=%s exem=%s 第%d轮被拒, 新cKey重试同档'
						% (defn, payload.get('exem'), attempt + 1))
					continue
				vi_list = (payload.get("vl") or {}).get("vi") or []
				if not isinstance(vi_list, list): vi_list = []
				cands = []
				for vi in vi_list:
					if not isinstance(vi, dict): continue
					try:
						fn = vi['fn']; fvkey = vi['fvkey']
						base = vi['ul']['ui'][0]['url'].rstrip('/') + '/'
					except Exception:
						continue
					if not fvkey: continue
					_vh = vi.get('vh') or 0
					if not _vh:
						_dn = str(vi.get('defn') or '')
						if _dn in fl_map: _vh = fl_map[_dn]
					_gd = 0
					_gm = re.search(r'gdvz(\d+)', fn or '')
					if _gm:
						_gd = {'10004': 1080, '10003': 720, '10002': 480}.get(_gm.group(1), 0)
					if _vh and _vh < 720: continue
					if ep:
						cand = (base + fn).rstrip('/') + '?vkey=' + fvkey
						cand += ep if ep.startswith(('&','?')) else ('&' + ep)
					else:
						cand = base + fn + '?vkey=' + fvkey + '&sdtfrom=' + sdtfrom + '&guid=' + guid
					_sel = 1 if str(vi.get('sl') or '') in ('1', 'True', 'true') else 0
					_h = _vh or _gd
					cands.append(((_sel, _h), _h, cand, (fn or '')[:30]))
				if cands:
					cands.sort(key=lambda x: x[0], reverse=True)
					_ysp_diag('playvinfo', 'defn=%s 服务端下发%d档 %s -> 采用最高可用档 vh=%s'
						% (defn, len(cands), [(c[1], c[3][:12]) for c in cands], cands[0][1]))
					return (cands[0][1], cands[0][2], False)
				return (None, 0, True)
			return (None, 0, False)

		_vh, _u, _rej = _once("fhd", _YSF_DOMAINS, 8)
		if _u:
			return _u

		vh, u, _ = _once('shd', _YSF_DOMAINS, 8)
		if u:
			_ysp_diag('playvinfo', '可播直链 vh=%s defn=shd(fhd 全部节点被拒后降级)' % vh)
			return u
		_ysp_diag('playvinfo', '★取流失败: fhd/shd 共 8 个节点均无有效 MP4 流, vid=%s' % vid)
		return ''

	def _ysp_is_vip(self, vid, timeout=5):
		import random, string, ssl, urllib.request, urllib.parse, time, json
		sdtfrom = '4330701'
		_DEFNS = _YSP_DEFN_VIP
		UAS = [
			"Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
			"Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
		]
		ctx = ssl._create_unverified_context()
		for attempt in range(2):
			for defn in _DEFNS:
				try:
					guid = _YSP_DEVICE_GUID
					ts = int(time.time())
					ck = self._ysp_ckey(vid, ts, guid, sdtfrom)
					if len(ck) < 20:
							time.sleep(0.3)
							continue
					params = {
						'guid':guid,'platform':sdtfrom,'vid':vid,'defn':defn,'charge':'0',
						'defaultfmt':'auto','otype':'json','defnpayver':'1','appVer':'1.2.3',
						'sphttps':'1','sphls':'1','spwm':'4','defsrc':'2','encryptVer':'8.1',
						'sdtfrom':sdtfrom,'cKey':ck
					}
					url = 'https://playvv.yangshipin.cn/playvinfo?' + urllib.parse.urlencode(params)
					hdr = {
						'User-Agent':UAS[attempt % len(UAS)],
						'Referer':'https://v.yangshipin.cn/','yspappid':'539073109','platform':'109',
						'app-platform':'m','app-version':'1.0.0','Accept':'*/*',
						'Accept-Language':'zh-CN,zh;q=0.9','Connection':'keep-alive'
					}
					raw = urllib.request.urlopen(urllib.request.Request(url,headers=hdr), timeout=timeout, context=ctx).read().decode('utf-8','replace')
					s = raw.strip()
					if s.startswith('('): s = s[1:]
					if s.endswith(')'): s = s[:-1]
					s = s.strip().rstrip(';').strip()
					jo = json.loads(s)
					exem = jo.get('exem')
					if exem not in (0, 2):
							continue
					if jo.get('vl') and jo['vl'].get('vi'):
						vi = jo['vl']['vi'][0]
						fvkey = vi.get('fvkey') or ''
						if len(fvkey) > 50 and vi.get('ul'):
							return False
					return True
				except Exception:
					continue
			if attempt < 1 and defn == _DEFNS[-1]:
				time.sleep(0.6)
		return False
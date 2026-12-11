# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║   QURESHIxOTP  ⚡  CLOUD HOST  —  PREMIUM EDITION  v4.0           ║
║   Small-caps UI · verified premium emoji · AI studio · API hub    ║
║   GitHub import · auto review · auto restart · colored keyboards  ║
╚══════════════════════════════════════════════════════════════════╝
Every single string the bot can ever print lives in the TEXT dict
below, already styled in small-caps and premium emoji. Nothing is
hard-coded at the call sites.
"""
import telebot
import subprocess
import os
import zipfile
import tempfile
import shutil
import time
import sqlite3
import json
import logging
import threading
import re
import sys
import uuid
import atexit
import signal
import requests
from datetime import datetime, timedelta
from html import escape as esc
from urllib.parse import quote
from telebot import types
from flask import Flask

# ══════════════════════════════════════════════════════════════════
#  CONFIG
# ══════════════════════════════════════════════════════════════════
TOKEN = '8667377952:AAH9VbQvY1UGR6vwS9JWUrTSWCkQuEJY9fY'
OWNER_ID = 7643191802
ADMIN_ID = 7643191802
OWNER_USERNAME = '@y7_krd'
UPDATE_CHANNEL = '@dev_y7_krd'
SUPPORT_USERNAME = '@y7_krd'

BOT_BRAND = 'Y7KRD_b_bbot'
BOT_TITLE = 'Y7krdtree_b_bbot ⚡ CLOUD HOST'
BOT_VERSION = '4.0 PREMIUM'
HEARTBEAT_MINUTES = 60

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_BOTS_DIR = os.path.join(BASE_DIR, 'upload_bots')
DATA_DIR = os.path.join(BASE_DIR, 'inf')
DATABASE_PATH = os.path.join(DATA_DIR, 'qx_v4.db')
LOG_DIR = os.path.join(DATA_DIR, 'logs')
LOGO_PATH = os.path.join(BASE_DIR, 'bot_logo.png')
LOGO_512 = os.path.join(BASE_DIR, 'bot_logo_512.png')

FREE_USER_LIMIT = 2
SUBSCRIBED_USER_LIMIT = 20
ADMIN_LIMIT = 99999
OWNER_LIMIT = float('inf')

API_URL = f"https://api.telegram.org/bot{TOKEN}"
AI_MODEL = "openai"
AI_TIMEOUT = 120

for _d in (UPLOAD_BOTS_DIR, DATA_DIR, LOG_DIR):
    os.makedirs(_d, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('qx')

bot = telebot.TeleBot(TOKEN, parse_mode='HTML')

# ══════════════════════════════════════════════════════════════════
#  FLASK KEEP-ALIVE
# ══════════════════════════════════════════════════════════════════
app = Flask('qx')


LANDING = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>QURESHIxOTP Cloud Host</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{min-height:100vh;display:flex;align-items:center;justify-content:center;
font-family:-apple-system,Segoe UI,Roboto,sans-serif;
background:radial-gradient(circle at 20% 10%,#0b1e3a,#05070f 60%,#000);color:#eaf2ff;padding:24px}
.card{max-width:640px;width:100%;border:1px solid rgba(90,160,255,.25);
border-radius:24px;padding:40px 34px;background:rgba(12,22,40,.72);
box-shadow:0 30px 80px rgba(0,120,255,.18),inset 0 1px 0 rgba(255,255,255,.06);
backdrop-filter:blur(14px);text-align:center}
.badge{display:inline-flex;align-items:center;gap:8px;font-size:13px;letter-spacing:.14em;
text-transform:uppercase;color:#7fd0ff;border:1px solid rgba(127,208,255,.35);
padding:7px 14px;border-radius:999px;margin-bottom:22px}
.dot{width:8px;height:8px;border-radius:50%;background:#35e08a;box-shadow:0 0 12px #35e08a}
h1{font-size:34px;line-height:1.15;letter-spacing:-.5px;
background:linear-gradient(92deg,#7fd0ff,#c8a6ff 55%,#ffd479);
-webkit-background-clip:text;background-clip:text;color:transparent;margin-bottom:14px}
p.sub{color:#9db2cf;font-size:15.5px;line-height:1.6;margin-bottom:28px}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-bottom:28px}
.tile{background:rgba(255,255,255,.03);border:1px solid rgba(120,170,255,.16);
border-radius:14px;padding:14px 16px;text-align:left}
.tile b{display:block;font-size:14px;color:#dbe9ff;margin-bottom:3px}
.tile span{font-size:12.5px;color:#8296b3}
.btn{display:inline-block;text-decoration:none;font-weight:600;font-size:15px;
padding:14px 30px;border-radius:14px;color:#04101f;
background:linear-gradient(92deg,#7fd0ff,#a9c2ff);box-shadow:0 12px 30px rgba(80,160,255,.35)}
.stats{margin-top:24px;font-size:12.5px;color:#6f86a5}
@media(max-width:520px){.grid{grid-template-columns:1fr}h1{font-size:27px}}
</style></head><body><div class="card">
<div class="badge"><span class="dot"></span> system online</div>
<h1>QURESHIxOTP Cloud Host</h1>
<p class="sub">Premium Python &amp; Node deployment engine on Telegram — env vars,
live logs, auto-restart, crash reports, AI code review and one-click deploys.</p>
<div class="grid">
<div class="tile"><b>Deploy in seconds</b><span>Upload a file or import a GitHub repo</span></div>
<div class="tile"><b>Always on</b><span>Watchdog + auto-restart keeps bots alive</span></div>
<div class="tile"><b>Full control</b><span>Env vars, requirements, editor, terminal</span></div>
<div class="tile"><b>AI built in</b><span>Generate, fix and review code instantly</span></div>
</div>
<a class="btn" href="https://t.me/KBraintree_b_bbot">Open @KBraintree_b_bbot</a>
<div class="stats">running processes: {{RUNNING}} &nbsp;·&nbsp; users: {{USERS}}</div>
</div></body></html>"""


@app.route('/')
def home():
    return (LANDING.replace('{{RUNNING}}', str(len(PROCS)))
                   .replace('{{USERS}}', str(len(USER_DATA))))


@app.route('/health')
def health():
    return json.dumps({"ok": True, "brand": "KBraintree_b_bbot",
                       "running": len(PROCS), "users": len(USER_DATA)})


def run_flask():
    port = int(os.environ.get("PORT", 8090))
    try:
        app.run(host='0.0.0.0', port=port, threaded=True)
    except Exception as e:
        logger.warning(f"Flask: {e}")


# ── Cloudflare Tunnel manager ──────────────────────────────────────────
CF_BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cloudflared')
CF_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cf.log')
CF_URL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cf_url.txt')
CF_PROC = {'p': None}


def cf_url():
    """Return the URL of the *currently running* tunnel (parsed from cf.log)."""
    try:
        with open(CF_LOG, 'r', errors='replace') as f:
            urls = re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com', f.read())
        if urls:
            u = urls[-1]
            try:
                with open(CF_URL_FILE, 'w') as g:
                    g.write(u)
            except Exception:
                pass
            return u
    except Exception:
        pass
    return ''


def cf_start():
    """Start a Cloudflare quick tunnel for the Flask port and cache the URL."""
    if not os.path.exists(CF_BIN):
        logger.warning('cloudflared binary missing')
        return ''
    port = int(os.environ.get("PORT", 8090))
    try:
        if CF_PROC['p'] and CF_PROC['p'].poll() is None:
            return cf_url()
        open(CF_LOG, 'w').close()
        try:
            os.remove(CF_URL_FILE)
        except Exception:
            pass
        CF_PROC['p'] = subprocess.Popen(
            [CF_BIN, 'tunnel', '--url', f'http://127.0.0.1:{port}', '--no-autoupdate'],
            stdout=open(CF_LOG, 'a'), stderr=subprocess.STDOUT,
            start_new_session=True)
        for _ in range(40):
            time.sleep(1)
            u = cf_url()
            if u:
                return u
    except Exception as e:
        logger.warning(f'cloudflared: {e}')
    return ''


def cf_supervise():
    """Keep the tunnel alive forever."""
    while True:
        try:
            if not (CF_PROC['p'] and CF_PROC['p'].poll() is None):
                u = cf_start()
                if u:
                    logger.info(f'cloudflare tunnel: {u}')
        except Exception:
            pass
        time.sleep(20)


def keep_alive():
    t = threading.Thread(target=run_flask, daemon=True)
    t.start()
    threading.Thread(target=cf_supervise, daemon=True).start()


# ══════════════════════════════════════════════════════════════════
#  SMALL-CAPS TEXT ENGINE
#  Every message is authored in plain English then converted here,
#  so the whole bot speaks one consistent "ᴀᴇꜱᴛʜᴇᴛɪᴄ" dialect.
# ══════════════════════════════════════════════════════════════════
_SC_MAP = {
    'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ꜰ',
    'g': 'ɢ', 'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ',
    'm': 'ᴍ', 'n': 'ɴ', 'o': 'ᴏ', 'p': 'ᴘ', 'q': 'ǫ', 'r': 'ʀ',
    's': 'ꜱ', 't': 'ᴛ', 'u': 'ᴜ', 'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x',
    'y': 'ʏ', 'z': 'ᴢ',
    'A': 'ᴀ', 'B': 'ʙ', 'C': 'ᴄ', 'D': 'ᴅ', 'E': 'ᴇ', 'F': 'ꜰ',
    'G': 'ɢ', 'H': 'ʜ', 'I': 'ɪ', 'J': 'ᴊ', 'K': 'ᴋ', 'L': 'ʟ',
    'M': 'ᴍ', 'N': 'ɴ', 'O': 'ᴏ', 'P': 'ᴘ', 'Q': 'ǫ', 'R': 'ʀ',
    'S': 'ꜱ', 'T': 'ᴛ', 'U': 'ᴜ', 'V': 'ᴠ', 'W': 'ᴡ', 'X': 'x',
    'Y': 'ʏ', 'Z': 'ᴢ',
}


def sc(text):
    """Convert latin letters to small-caps. Tags, digits, emoji untouched."""
    return ''.join(_SC_MAP.get(ch, ch) for ch in str(text))


DIV = "─" * 22
DIV2 = "━" * 20


def line(label=None):
    return f"<b>{DIV}</b>"


# ══════════════════════════════════════════════════════════════════
#  VERIFIED PREMIUM EMOJI MAP  (every ID validated through
#  getCustomEmojiStickers + getStickerSet before being used)
# ══════════════════════════════════════════════════════════════════
_RAW = {
    'ok': ('5213395028038132311', '✅'),
    'no': ('6305371560895059256', '❌'),
    'warn': ('5447381715293074599', '⚠️'),
    'admin': ('5445146408153806223', '📊'),
    'user': ('6305567931094799326', '👤'),
    'users': ('5372926953978341366', '👥'),
    'money': ('5472030678633684592', '💸'),
    'moneybag': ('6305322787246445607', '💰'),
    'msg': ('5212979421232768107', '💬'),
    'rocket': ('5213073897628378814', '🚀'),
    'pin': ('5213467995237524118', '📌'),
    'hi': ('5204014454391453237', '👋'),
    'add': ('5213334683747622442', '➕'),
    'rem': ('6307665627481903641', '➖'),
    'view': ('5316697989463418930', '👀'),
    'wait': ('5451732530048802485', '⏳'),
    'bell': ('5215287197355221211', '🔔'),
    'crown': ('5467406098367521267', '👑'),
    'gear': ('6305523473888318717', '⚙️'),
    'check': ('5213395028038132311', '✅'),
    'file': ('5447389837076231920', '📁'),
    'folder': ('5447282724886839705', '📂'),
    'key': ('5445373775132522312', '🔑'),
    'join': ('6305290510567216489', '➡️'),
    'upload': ('5433614747381538714', '📤'),
    'download': ('5433811242135331842', '📥'),
    'card': ('6307619770116084339', '💳'),
    'robot': ('6305392357126705631', '🤖'),
    'phone': ('6305088797428159363', '📞'),
    'mobile': ('6305313784994992757', '📱'),
    'lock': ('5212922083419364493', '🔒'),
    'unlock': ('5213045757002654128', '🔓'),
    'green': ('6305289196307223491', '🟢'),
    'red': ('6307569707977282265', '🔴'),
    'orange': ('6305269864659425312', '🟠'),
    'snake': ('5409076727341130651', '🐍'),
    'box': ('6305416769720816837', '📦'),
    'point': ('5471978009449731768', '👉'),
    'party': ('5204035486846304697', '🎉'),
    'id': ('5888781182249738113', '🆔'),
    'ring': ('5780403162913444711', '🔰'),
    'back': ('5352759161945867747', '🔙'),
    'traffic': ('6116255930284775416', '🚦'),
    'stop': ('5213375150929487252', '🚫'),
    'shield': ('5212982655343141065', '🛡️'),
    'boom': ('5469785308386041323', '💥'),
    'gem': ('6305183965313503935', '💎'),
    'star': ('6010193314932855525', '⭐'),
    'globe': ('6305572423630590693', '🌐'),
    'link': ('5213427596775137448', '🔗'),
    'memo': ('5444889156792646660', '📝'),
    'tools': ('5203938480714955889', '🛠'),
    'brain': ('5237799019329105246', '🧠'),
    'skull': ('5204050278713672956', '💀'),
    'gift': ('6305039783261378335', '🎁'),
    'free': ('5364112491381006601', '🆓'),
    'refresh': ('5264727218734524899', '🔄'),
    'camera': ('5213062739303342849', '📸'),
    'hundred': ('5206318837489743801', '💯'),
    'thumbsup': ('6307360289666897305', '👍'),
    'chart': ('6307650135534866236', '📈'),
    'clock': ('5805429164253123352', '🕐'),
    'clipboard': ('5445260044398524944', '📋'),
    'desktop': ('5447607759421863856', '🖥'),
    'page': ('5447421246172069841', '📄'),
    'sparkles': ('5190405730254995428', '✨'),
    'heart': ('5444887644964159628', '❤️'),
    'fire': ('5213049150026818687', '🔥'),
    'zap': ('5803376565022629640', '⚡'),
    'grin': ('5203934799927982256', '😀'),
    'blush': ('5397866377367268054', '😊'),
    'cry': ('5456218262612223748', '😢'),
    'angry': ('5334549028891796220', '😠'),
    'flagbd': ('5222131025877936317', '🇧🇩'),
    'flagin': ('5447419223242449630', '🇮🇳'),
    'dollar': ('4956601935592424315', '💵'),
    'slot': ('5280592870875612496', '🎰'),
    'cart': ('6305371827183031192', '🛒'),
    'megaphone': ('5204307238017056642', '📢'),
    'music': ('5213327777440215185', '🎵'),
    'video': ('6307820022966261573', '🎥'),
    'airplane': ('6305294607966016780', '✈️'),
    'snow': ('5431895003821513760', '❄️'),
    'apple': ('6305122598820778672', '🍎'),
    'greenapple': ('5337132498965010628', '🍏'),
    'bag': ('5444924349754667822', '💼'),
    'police': ('6271387924223234127', '👮'),
    'teacher': ('5373039692574893940', '👨\u200d🏫'),
    'coder': ('5190498849440931467', '👨\u200d💻'),
    'medal': ('5280735858926822987', '🥇'),
    'medal2': ('5193102965421917083', '🎖'),
    'flower': ('5440354006335495210', '🌸'),
    'chain': ('6001078118725456537', '⛓'),
    'wavy': ('5255850698154716381', '➿'),
    'one': ('6109333310587018875', '1️⃣'),
    'mail': ('5472019095106886003', '💌'),
    'mailbox': ('5445163772706582819', '📬'),
    'book': ('5863854008107539809', '📘'),
    'bird': ('6305468064515232981', '🐦'),
    'facepalm': ('5282785636363807099', '🤦\u200d♂️'),
    'moneyface': ('6305511636958450458', '🤑'),
    'eye': ('5192966041864520045', '👁'),
    'wave': ('6206007930588762926', '〽️'),
    'cool': ('5289650686319929628', '😎'),
    'sleep': ('5371009319800150304', '😪'),
    'think': ('5402461597237004802', '🧐'),
    'baby': ('5411128690916467494', '🍼'),
    'evil': ('5314322812419186810', '😈'),
    'rainbow': ('5427042798878610107', '🌈'),
    'gun': ('5222486447306602688', '🔫'),
    'purple': ('5449468596952507859', '💜'),
    'blue': ('5449759615346548186', '💙'),
    'sparkle2': ('5465540480538254161', '💖'),
    'whiteheart': ('5451714942157724312', '🤍'),
    'doubleexcl': ('5467890025217661107', '‼️'),
    'new': ('5361979468887893611', '🆕'),
    'cool2': ('5362038683602002650', '🆒'),
    'free2': ('5364112491381006601', '🆓'),
    'ok2': ('5363850326577259091', '🆗'),
    'up': ('5364105043907716258', '🆙'),
    'down': ('6305298048234820418', '⬇️'),
    'forward': ('5803244322979585969', '⏩'),
    'soon': ('5355075407743826720', '🔜'),
    'question': ('5467666648263564704', '❓'),
    'excl': ('4956368164817470478', '❗'),
    'copyright': ('5229177516727478228', '©️'),
    'registered': ('5445373981290952548', '®️'),
    'tm': ('6305568094303556720', '™️'),
    'hash': ('6147864415682174588', '#️⃣'),
    'zero': ('5832379611589123457', '0️⃣'),
    'two': ('6111445103056786552', '2️⃣'),
    'three': ('6111929373504312169', '3️⃣'),
    'four': ('5352566657216714037', '4️⃣'),
    'five': ('5353086880835474989', '5️⃣'),
    'six': ('5354859211975071385', '6️⃣'),
    'seven': ('5352859127309707652', '7️⃣'),
    'eight': ('5352957533600389988', '8️⃣'),
    'nine': ('5353060913463204207', '9️⃣'),
    'plus': ('5213334683747622442', '➕'),
    'minus': ('6307665627481903641', '➖'),
    'divide': ('5226470789682833538', '➗'),
    'multiply': ('6307742799454277700', '✖️'),
    'recycle': ('5911100572508885928', '♻️'),
    'warning2': ('6305408308635242957', '🚨'),
    'nuclear': ('6120637093279438125', '☢️'),
    'compass': ('5203945120734395305', '🧭'),
    'trophy': ('5190773336505858294', '🏆'),
    'target': ('5350460637182993292', '🎯'),
    'dart': ('5350460637182993292', '🎯'),
    'dice': ('6262444011311601221', '🎲'),
    'joystick': ('6305453916892960440', '🕹'),
    'game': ('6305335423040229533', '🎮'),
    'headphone': ('5445276884965291212', '🎧'),
    'mic': ('5213138008605204939', '🎤'),
    'guitar': ('5465665777619204788', '🎸'),
    'paint': ('6305341328620262087', '🎨'),
    'book2': ('5373098009640836781', '📚'),
    'news': ('5433982607035474385', '📰'),
    'calendar': ('5352585194295564660', '📅'),
    'alarm': ('5445350406215465190', '⏰'),
    'hourglass': ('5803103229008944949', '⌛'),
    'satellite': ('5447448489149625830', '📡'),
    'battery': ('5913513644049570217', '🔋'),
    'bulb': ('5204391234692462782', '💡'),
    'wrench': ('5803023402746781504', '🔧'),
    'nut': ('5260249805522744465', '🔩'),
    'magnet': ('5377535110289576661', '🧲'),
    'flask': ('5411512278740640309', '🧪'),
    'dna': ('5438365861679213990', '🧬'),
    'microscope': ('5379679518740978720', '🔬'),
    'telescope': ('5372846474881146350', '🔭'),
    'stethoscope': ('5359299744302639114', '🩺'),
    'pill': ('5433635625217563352', '💊'),
    'syringe': ('5472317878801800869', '💉'),
    'bandage': ('5204465816799559550', '🩹'),
    'globe2': ('5399898266265475100', '🌍'),
    'sun': ('5447425115937602108', '☀️'),
    'moon': ('4958941455818163141', '🌙'),
    'cloud': ('5287571024500498635', '☁️'),
    'rain': ('5267456597436699660', '🌧️'),
    'leaf': ('4956468890390496140', '🍃'),
    'rose': ('5440911110838425969', '🌹'),
    'sunflower': ('5211226911367257670', '🌻'),
    'cactus': ('5449820402018688838', '🌵'),
    'tree': ('5449918202718985124', '🌳'),
    'palm': ('5449372007432985754', '🌴'),
    'earth': ('5397575638146110953', '🌎'),
    'comet': ('4958845510543737828', '☄️'),
    'galaxy': ('6307296303244120523', '🌌'),
    'droplet': ('5393512611968995988', '💧'),
    'ocean': ('6305188517978838558', '🌊'),
    'snowflake': ('5431895003821513760', '❄️'),
    'cat': ('5336985572428757981', '🐱'),
    'code': ('5431376038628171216', '💻'),
    'coin': ('6305248703355557094', '🪙'),
    'convert': ('5264727218734524899', '🔄'),
    'dot': ('6242471816384746402', '🔹'),
    'fix': ('5803023402746781504', '🔧'),
    'fork': ('5379609025442759215', '🍴'),
    'github': ('5352815688010441881', '🐙'),
    'grid': ('5339349689932213892', '🔳'),
    'info': ('6305440508005062013', 'ℹ️'),
    'ip': ('6305572423630590693', '🌐'),
    'joke': ('5458587027270280607', '😂'),
    'loading': ('5451732530048802485', '⏳'),
    'logs': ('5447421246172069841', '📄'),
    'pencil': ('5204385612580275166', '✏️'),
    'play': ('6305567793655846316', '▶️'),
    'quote': ('5212979421232768107', '💬'),
    'review': ('5444989577422993015', '🔍'),
    'server': ('5447607759421863856', '🖥'),
    'sparkle': ('5190405730254995428', '✨'),
    'speed': ('5213073897628378814', '🚀'),
    'support': ('5445276884965291212', '🎧'),
    'time': ('5805429164253123352', '🕐'),
    'translate': ('5399898266265475100', '🌍'),
    'trash': ('5213025184109305843', '🗑'),
    'weather': ('5283097055852503586', '🌦'),
    'at': ('6305124565915799541', '📧'),
    'bolt': ('6242059044257797959', '⚡'),
}

_RAW.update({
    'env': ('5803023402746781504', '\U0001f527'),
    'req': ('6305416769720816837', '\U0001f4e6'),
    'res': ('5445146408153806223', '\U0001f4ca'),
    'term': ('5447607759421863856', '\U0001f5a5'),
    'backup': ('5215684705168401226', '\U0001f4be'),
    'edit': ('5204385612580275166', '\u270f\ufe0f'),
    'crash': ('5444856076954520455', '\U0001f9fe'),
    'plan': ('5467406098367521267', '\U0001f451'),
    'ref': ('5377599075237502153', '\U0001f39f'),
    'monitor': ('5212982655343141065', '\U0001f6e1'),
    'deploy': ('5213073897628378814', '\U0001f680'),
    'live': ('5447448489149625830', '\U0001f4e1'),
    'db': ('5447257461889202335', '\U0001f5c4'),
    'cron': ('5305251768475592088', '\u23f0'),
    'clone': ('5438365861679213990', '\U0001f9ec'),
    'search': ('5445255929819854310', '\U0001f50e'),
    'kill': ('5372865660500067203', '\u2620\ufe0f'),
    'save': ('5215684705168401226', '\U0001f4be'),
    'key2': ('5445373775132522312', '\U0001f511'),
    'chart2': ('6307650135534866236', '\U0001f4c8'),
    'bell2': ('5215287197355221211', '\U0001f514'),
    'new2': ('6001519117377475123', '\U0001f195'),
    'up2': ('6305584385114511485', '\u2b06\ufe0f'),
})
_RAW['restart'] = _RAW['refresh']
_RAW['port'] = _RAW['server']


PEM = {k: '<tg-emoji emoji-id="%s">%s</tg-emoji>' % (v[0], v[1]) for k, v in _RAW.items()}
EID = {k: v[0] for k, v in _RAW.items()}


def pe(key, fallback=''):
    """Premium emoji HTML entity, or a safe fallback glyph."""
    return PEM.get(key, fallback)


# ══════════════════════════════════════════════════════════════════
#  TEXT DICTIONARY — the single source of every bot sentence
# ══════════════════════════════════════════════════════════════════

TX_WELCOME = """<blockquote><tg-emoji emoji-id="6242059044257797959">⚡</tg-emoji> <b>ǫᴜʀᴇꜱʜɪxᴏᴛᴘ ᴄʟᴏᴜᴅ ʜᴏꜱᴛ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<i>ᴘʀᴇᴍɪᴜᴍ ᴘʏᴛʜᴏɴ · ɴᴏᴅᴇ · ᴀɪ ᴅᴇᴘʟᴏʏᴍᴇɴᴛ ᴇɴɢɪɴᴇ</i>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> ᴡᴇʟᴄᴏᴍᴇ ʙᴀᴄᴋ, <b>{name}</b> <tg-emoji emoji-id="6206007930588762926">〽️</tg-emoji>
<tg-emoji emoji-id="5888781182249738113">🆔</tg-emoji> ʏᴏᴜʀ ɪᴅ: <code>{uid}</code>
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ʀᴀɴᴋ: <b>{rank}</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ꜰɪʟᴇꜱ: <b>{files}</b> / <b>{limit}</b>
<tg-emoji emoji-id="5805429164253123352">🕐</tg-emoji> ꜱᴇʀᴠᴇʀ ᴛɪᴍᴇ: <code>{time}</code>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴘɪᴄᴋ ᴀ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ — ᴅᴇᴘʟᴏʏ ᴀ ʙᴏᴛ, ꜱᴇᴛ ᴇɴᴠ ᴠᴀʀꜱ, ᴡᴀᴛᴄʜ ʟɪᴠᴇ ʟᴏɢꜱ.
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> <i>ʏᴏᴜʀ ꜰɪʟᴇꜱ ʀᴜɴ ɪꜱᴏʟᴀᴛᴇᴅ, ʟᴏɢɢᴇᴅ, ᴍᴏɴɪᴛᴏʀᴇᴅ ᴀɴᴅ ᴀᴜᴛᴏ ʀᴇꜱᴛᴀʀᴛᴇᴅ.</i></blockquote>"""

TX_HELP = """<blockquote><tg-emoji emoji-id="5863854008107539809">📘</tg-emoji> <b>ᴄᴏᴍᴍᴀɴᴅ ɢᴜɪᴅᴇ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> <code>/start</code> — ᴏᴘᴇɴ ᴛʜᴇ ᴍᴀɪɴ ᴘᴀɴᴇʟ
<tg-emoji emoji-id="5433614747381538714">📤</tg-emoji> <code>/upload</code> — ꜱᴇɴᴅ ᴀ .ᴘʏ .ᴊꜱ ᴏʀ .ᴢɪᴘ ꜰɪʟᴇ
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> <code>/files</code> — ʟɪꜱᴛ, ʀᴜɴ, ꜱᴛᴏᴘ, ᴅᴇʟᴇᴛᴇ ʏᴏᴜʀ ʙᴏᴛꜱ
<tg-emoji emoji-id="5803023402746781504">🔧</tg-emoji> <code>/env</code> — ᴘᴇʀ ʙᴏᴛ ᴇɴᴠɪʀᴏɴᴍᴇɴᴛ ᴠᴀʀɪᴀʙʟᴇꜱ
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> <code>/req</code> — ɪɴꜱᴛᴀʟʟ ʀᴇǫᴜɪʀᴇᴍᴇɴᴛꜱ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ
<tg-emoji emoji-id="5445146408153806223">📊</tg-emoji> <code>/res</code> — ᴄᴘᴜ ᴀɴᴅ ʀᴀᴍ ᴘᴇʀ ʀᴜɴɴɪɴɢ ʙᴏᴛ
<tg-emoji emoji-id="5447448489149625830">📡</tg-emoji> <code>/logs</code> — ʟɪᴠᴇ ʟᴏɢ ᴛᴀɪʟ ᴡɪᴛʜ ʀᴇꜰʀᴇꜱʜ
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> <code>/restart</code> — ʀᴇꜱᴛᴀʀᴛ ᴏɴᴇ ʙᴏᴛ ᴏʀ ᴀʟʟ ʙᴏᴛꜱ
<tg-emoji emoji-id="5212982655343141065">🛡</tg-emoji> <code>/monitor</code> — ᴜᴘᴛɪᴍᴇ ᴡᴀᴛᴄʜᴅᴏɢ ᴀɴᴅ ᴀʟᴇʀᴛꜱ
<tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> <code>/deploy</code> — ᴅᴇᴘʟᴏʏ ꜱᴛʀᴀɪɢʜᴛ ꜰʀᴏᴍ ɢɪᴛʜᴜʙ
<tg-emoji emoji-id="5215684705168401226">💾</tg-emoji> <code>/backup</code> — ᴅᴏᴡɴʟᴏᴀᴅ ᴀʟʟ ʏᴏᴜʀ ꜰɪʟᴇꜱ ᴀꜱ ᴢɪᴘ
<tg-emoji emoji-id="5204385612580275166">✏️</tg-emoji> <code>/edit</code> — ᴠɪᴇᴡ ᴏʀ ᴘᴀᴛᴄʜ ᴀ ꜰɪʟᴇ ɪɴ ᴘʟᴀᴄᴇ
<tg-emoji emoji-id="5444856076954520455">🧾</tg-emoji> <code>/crashes</code> — ᴄʀᴀꜱʜ ʀᴇᴘᴏʀᴛꜱ ᴀɴᴅ ᴇxɪᴛ ᴄᴏᴅᴇꜱ
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> <code>/plan</code> — ʟɪᴍɪᴛꜱ ᴀɴᴅ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴꜱ
<tg-emoji emoji-id="5377599075237502153">🎟</tg-emoji> <code>/ref</code> — ʏᴏᴜʀ ʀᴇꜰᴇʀʀᴀʟ ʟɪɴᴋ ᴀɴᴅ ʀᴇᴡᴀʀᴅꜱ
<tg-emoji emoji-id="6307650135534866236">📈</tg-emoji> <code>/stats</code> — ᴜꜱᴀɢᴇ ᴀɴᴅ ꜱᴇʀᴠᴇʀ ʟᴏᴀᴅ
<tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> <code>/speed</code> — ʟᴀᴛᴇɴᴄʏ ʙᴇɴᴄʜᴍᴀʀᴋ
<tg-emoji emoji-id="6305523473888318717">⚙️</tg-emoji> <code>/admin</code> — ᴏᴡɴᴇʀ ᴄᴏɴꜱᴏʟᴇ
<tg-emoji emoji-id="5447607759421863856">🖥</tg-emoji> <code>/term</code> — ᴏᴡɴᴇʀ ꜱʜᴇʟʟ, ʀᴜɴ ᴀɴʏ ᴄᴏᴍᴍᴀɴᴅ
<tg-emoji emoji-id="5447607759421863856">🖥</tg-emoji> <code>/port</code> — ꜱᴇᴇ ᴇᴠᴇʀʏ ʟɪꜱᴛᴇɴɪɴɢ ᴘᴏʀᴛ
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <code>/web</code> — ᴘᴜʙʟɪᴄ ᴄʟᴏᴜᴅꜰʟᴀʀᴇ ᴘᴀɴᴇʟ ᴜʀʟ
<tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> <code>/ai</code> — ᴀɪ ᴄᴏᴅᴇ ꜱᴛᴜᴅɪᴏ
<tg-emoji emoji-id="5352815688010441881">🐙</tg-emoji> <code>/github</code> — ɪᴍᴘᴏʀᴛ ᴀ ᴘᴜʙʟɪᴄ ʀᴇᴘᴏꜱɪᴛᴏʀʏ
<tg-emoji emoji-id="5190405730254995428">✨</tg-emoji> <code>/test</code> — ᴘʀᴇᴍɪᴜᴍ ᴛᴇꜱᴛ ᴄᴀʀᴅ
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> <code>/id</code> — ʏᴏᴜʀ ᴛᴇʟᴇɢʀᴀᴍ ɪᴅ ᴀɴᴅ ʀᴀɴᴋ
<tg-emoji emoji-id="5863854008107539809">📘</tg-emoji> <code>/help</code> — ᴛʜɪꜱ ɢᴜɪᴅᴇ
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴇᴠᴇʀʏ ᴄᴏᴍᴍᴀɴᴅ ᴀʟꜱᴏ ᴇxɪꜱᴛꜱ ᴀꜱ ᴀ ᴄᴏʟᴏʀᴇᴅ ᴋᴇʏʙᴏᴀʀᴅ ʙᴜᴛᴛᴏɴ.</blockquote>"""

TX_MENU = """<blockquote><tg-emoji emoji-id="5339349689932213892">🔳</tg-emoji> <b>ᴄᴏɴᴛʀᴏʟ ᴘᴀɴᴇʟ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5433614747381538714">📤</tg-emoji> ᴜᴘʟᴏᴀᴅ — ᴅᴇᴘʟᴏʏ ᴘʏ / ᴊꜱ / ᴢɪᴘ
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ᴍʏ ꜰɪʟᴇꜱ — ᴍᴀɴᴀɢᴇ ʀᴜɴɴɪɴɢ ʙᴏᴛꜱ
<tg-emoji emoji-id="5803023402746781504">🔧</tg-emoji> ᴇɴᴠ ᴠᴀʀꜱ — ꜱᴇᴄʀᴇᴛꜱ ᴀɴᴅ ᴄᴏɴꜰɪɢ
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> ʀᴇǫᴜɪʀᴇᴍᴇɴᴛꜱ — ᴀᴜᴛᴏ ɪɴꜱᴛᴀʟʟ ᴅᴇᴘꜱ
<tg-emoji emoji-id="5445146408153806223">📊</tg-emoji> ʀᴇꜱᴏᴜʀᴄᴇꜱ — ᴄᴘᴜ ᴀɴᴅ ʀᴀᴍ ᴘᴇʀ ʙᴏᴛ
<tg-emoji emoji-id="5447448489149625830">📡</tg-emoji> ʟɪᴠᴇ ʟᴏɢꜱ — ᴛᴀɪʟ ᴏᴜᴛᴘᴜᴛ
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> ʀᴇꜱᴛᴀʀᴛ — ᴏɴᴇ ᴏʀ ᴀʟʟ ʙᴏᴛꜱ
<tg-emoji emoji-id="5212982655343141065">🛡</tg-emoji> ᴍᴏɴɪᴛᴏʀ — ᴜᴘᴛɪᴍᴇ ᴀʟᴇʀᴛꜱ
<tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> ᴅᴇᴘʟᴏʏ — ɢɪᴛʜᴜʙ ᴛᴏ ꜱᴇʀᴠᴇʀ
<tg-emoji emoji-id="5215684705168401226">💾</tg-emoji> ʙᴀᴄᴋᴜᴘ — ᴇxᴘᴏʀᴛ ᴇᴠᴇʀʏᴛʜɪɴɢ
<tg-emoji emoji-id="5204385612580275166">✏️</tg-emoji> ᴇᴅɪᴛᴏʀ — ᴘᴀᴛᴄʜ ꜰɪʟᴇꜱ ɪɴ ᴘʟᴀᴄᴇ
<tg-emoji emoji-id="5444856076954520455">🧾</tg-emoji> ᴄʀᴀꜱʜᴇꜱ — ᴇxɪᴛ ᴄᴏᴅᴇꜱ ᴀɴᴅ ᴇʀʀᴏʀꜱ
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ᴛᴀᴘ ᴀɴʏ ʙᴜᴛᴛᴏɴ ʙᴇʟᴏᴡ ᴛᴏ ᴄᴏɴᴛɪɴᴜᴇ.</i></blockquote>"""

TX_UPLOAD = """<blockquote><tg-emoji emoji-id="5433614747381538714">📤</tg-emoji> <b>ᴜᴘʟᴏᴀᴅ ᴀ ʙᴏᴛ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ꜱᴇɴᴅ ᴍᴇ ᴀ <code>.py</code>, <code>.js</code> ᴏʀ <code>.zip</code> ꜰɪʟᴇ ᴀꜱ ᴀ ᴅᴏᴄᴜᴍᴇɴᴛ.
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> ᴅᴇᴘᴇɴᴅᴇɴᴄɪᴇꜱ ᴀʀᴇ ɪɴꜱᴛᴀʟʟᴇᴅ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ꜰʀᴏᴍ ʀᴇǫᴜɪʀᴇᴍᴇɴᴛꜱ.ᴛxᴛ ᴏʀ ᴘᴀᴄᴋᴀɢᴇ.ᴊꜱᴏɴ.
<tg-emoji emoji-id="5803023402746781504">🔧</tg-emoji> ꜱᴇᴛ ꜱᴇᴄʀᴇᴛꜱ ʟᴀᴛᴇʀ ᴡɪᴛʜ <code>/env</code>, ɴᴇᴠᴇʀ ɪɴꜱɪᴅᴇ ᴛʜᴇ ᴄᴏᴅᴇ.
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> ᴇᴠᴇʀʏ ᴜᴘʟᴏᴀᴅ ɪꜱ ǫᴜᴇᴜᴇᴅ ꜰᴏʀ ᴀᴘᴘʀᴏᴠᴀʟ, ᴛʜᴇɴ ᴀɪ ʀᴇᴠɪᴇᴡᴇᴅ.
<tg-emoji emoji-id="5447381715293074599">⚠️</tg-emoji> <i>ɴᴇᴠᴇʀ ᴜᴘʟᴏᴀᴅ ᴀ ꜰɪʟᴇ ᴛʜᴀᴛ ᴄᴏɴᴛᴀɪɴꜱ ʏᴏᴜʀ ᴘʀɪᴠᴀᴛᴇ ᴋᴇʏꜱ.</i></blockquote>"""

TX_UPLOAD_OK = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ꜰɪʟᴇ ʀᴇᴄᴇɪᴠᴇᴅ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ɴᴀᴍᴇ: <code>{name}</code>
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ꜱɪᴢᴇ: <b>{size}</b>
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> ꜱᴛᴀᴛᴜꜱ: <b>ᴡᴀɪᴛɪɴɢ ꜰᴏʀ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ</b>
<tg-emoji emoji-id="5215287197355221211">🔔</tg-emoji> <i>ʏᴏᴜ ᴡɪʟʟ ʙᴇ ɴᴏᴛɪꜰɪᴇᴅ ᴛʜᴇ ᴍᴏᴍᴇɴᴛ ɪᴛ ɪꜱ ᴀᴘᴘʀᴏᴠᴇᴅ.</i></blockquote>"""

TX_UPLOAD_BAD = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <b>ᴜɴꜱᴜᴘᴘᴏʀᴛᴇᴅ ꜰɪʟᴇ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴏɴʟʏ <code>.py</code>, <code>.js</code> ᴀɴᴅ <code>.zip</code> ᴀʀᴇ ᴀᴄᴄᴇᴘᴛᴇᴅ.</blockquote>"""

TX_LIMIT = """<blockquote><tg-emoji emoji-id="5212922083419364493">🔒</tg-emoji> <b>ꜰɪʟᴇ ʟɪᴍɪᴛ ʀᴇᴀᴄʜᴇᴅ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ʏᴏᴜ ᴀʟʀᴇᴀᴅʏ ʜᴏꜱᴛ <b>{files}</b> ᴏꜰ <b>{limit}</b> ᴀʟʟᴏᴡᴇᴅ ꜰɪʟᴇꜱ.
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ᴘʀᴇᴍɪᴜᴍ ɢɪᴠᴇꜱ ʏᴏᴜ <b>{sub}</b> ꜱʟᴏᴛꜱ.
<tg-emoji emoji-id="5445276884965291212">🎧</tg-emoji> ᴄᴏɴᴛᴀᴄᴛ @ᴜʙᴀɪᴅᴜʟʟᴀʜxᴠᴇʀꜱᴇ</blockquote>"""

TX_FILES_EMPTY = """<blockquote><tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> <b>ɴᴏ ꜰɪʟᴇꜱ ʏᴇᴛ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴜᴘʟᴏᴀᴅ ʏᴏᴜʀ ꜰɪʀꜱᴛ ʙᴏᴛ ᴀɴᴅ ɪᴛ ᴡɪʟʟ ᴀᴘᴘᴇᴀʀ ʜᴇʀᴇ.</blockquote>"""

TX_FILES_HEAD = """<blockquote><tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> <b>ʏᴏᴜʀ ꜰɪʟᴇꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> ᴏᴡɴᴇʀ: <code>{uid}</code>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ᴛᴏᴛᴀʟ: <b>{count}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʀᴜɴɴɪɴɢ: <b>{running}</b>
<b>────────────────────</b></blockquote>"""

TX_FILE_ROW = """<blockquote>{n}. <tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> <code>{name}</code>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ꜱᴛᴀᴛᴜꜱ: {status}
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ꜱɪᴢᴇ: <b>{size}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴘɪᴅ: <code>{pid}</code>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴜᴘᴛɪᴍᴇ: <b>{uptime}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʀᴇꜱᴛᴀʀᴛꜱ: <b>{restarts}</b></blockquote>"""

TX_RUNNING = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> ʀᴜɴɴɪɴɢ</blockquote>"""

TX_STOPPED = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> ꜱᴛᴏᴘᴘᴇᴅ</blockquote>"""

TX_FILE_ACTIONS = """<blockquote><tg-emoji emoji-id="6305523473888318717">⚙️</tg-emoji> <b>ꜰɪʟᴇ ᴀᴄᴛɪᴏɴꜱ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴜꜱᴇ ᴛʜᴇ ʙᴜᴛᴛᴏɴꜱ ᴜɴᴅᴇʀ ᴇᴀᴄʜ ꜰɪʟᴇ, ᴏʀ ᴛʏᴘᴇ:
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> <code>run filename.py</code>
<tg-emoji emoji-id="5213375150929487252">🚫</tg-emoji> <code>stop filename.py</code>
<tg-emoji emoji-id="5213025184109305843">🗑</tg-emoji> <code>delete filename.py</code>
<tg-emoji emoji-id="5447421246172069841">📄</tg-emoji> <code>logs filename.py</code>
<tg-emoji emoji-id="5803023402746781504">🔧</tg-emoji> <code>env filename.py KEY=value</code></blockquote>"""

TX_STATS = """<blockquote><tg-emoji emoji-id="6307650135534866236">📈</tg-emoji> <b>ꜱᴛᴀᴛɪꜱᴛɪᴄꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> ʏᴏᴜʀ ɪᴅ: <code>{uid}</code>
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ʀᴀɴᴋ: <b>{rank}</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ʏᴏᴜʀ ꜰɪʟᴇꜱ: <b>{files}</b> / <b>{limit}</b>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ʀᴜɴɴɪɴɢ ɴᴏᴡ: <b>{running}</b>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5447607759421863856">🖥</tg-emoji> <b>ꜱᴇʀᴠᴇʀ ʟᴏᴀᴅ</b>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴄᴘᴜ: <b>{cpu}%</b>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʀᴀᴍ: <b>{ram}%</b> ᴏꜰ {ram_total}
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴅɪꜱᴋ: <b>{disk}%</b>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴜᴘᴛɪᴍᴇ: <b>{uptime}</b>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5372926953978341366">👥</tg-emoji> ᴜꜱᴇʀꜱ: <b>{users}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴘʀᴏᴄᴇꜱꜱᴇꜱ: <b>{procs}</b></blockquote>"""

TX_SPEED = """<blockquote><tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> <b>ʟᴀᴛᴇɴᴄʏ ʙᴇɴᴄʜᴍᴀʀᴋ</b> <tg-emoji emoji-id="6242059044257797959">⚡</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴛᴇʟᴇɢʀᴀᴍ ᴀᴘɪ: <b>{api} ᴍꜱ</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴀɪ ᴇɴɢɪɴᴇ: <b>{ai} ᴍꜱ</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴅᴀᴛᴀʙᴀꜱᴇ: <b>{db} ᴍꜱ</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ꜱʏꜱᴛᴇᴍ: <b>{sys} ᴍꜱ</b>
<b>────────────────────</b>
<tg-emoji emoji-id="6307650135534866236">📈</tg-emoji> ᴠᴇʀᴅɪᴄᴛ: <b>{verdict}</b></blockquote>"""

TX_ENV_HOME = """<blockquote><tg-emoji emoji-id="5803023402746781504">🔧</tg-emoji> <b>ᴇɴᴠɪʀᴏɴᴍᴇɴᴛ ᴠᴀʀɪᴀʙʟᴇꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ꜱᴇᴄʀᴇᴛꜱ ᴀʀᴇ ɪɴᴊᴇᴄᴛᴇᴅ ɪɴᴛᴏ ᴛʜᴇ ᴘʀᴏᴄᴇꜱꜱ ᴀᴛ ʟᴀᴜɴᴄʜ, ɴᴇᴠᴇʀ ꜱᴛᴏʀᴇᴅ ɪɴ ᴄᴏᴅᴇ.
<tg-emoji emoji-id="5445373775132522312">🔑</tg-emoji> <code>/env bot.py KEY=value</code> — ꜱᴇᴛ ᴏʀ ᴜᴘᴅᴀᴛᴇ
<tg-emoji emoji-id="5316697989463418930">👀</tg-emoji> <code>/env bot.py</code> — ʟɪꜱᴛ ᴋᴇʏꜱ ꜰᴏʀ ᴛʜᴀᴛ ʙᴏᴛ
<tg-emoji emoji-id="5213025184109305843">🗑</tg-emoji> <code>/env bot.py KEY-</code> — ᴅᴇʟᴇᴛᴇ ᴀ ᴋᴇʏ
<b>────────────────────</b>
{list}</blockquote>"""

TX_ENV_SET = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ᴠᴀʀɪᴀʙʟᴇ ꜱᴀᴠᴇᴅ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ʙᴏᴛ: <code>{name}</code>
<tg-emoji emoji-id="5445373775132522312">🔑</tg-emoji> ᴋᴇʏ: <code>{key}</code>
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> <i>ʀᴇꜱᴛᴀʀᴛ ᴛʜᴇ ʙᴏᴛ ᴛᴏ ᴀᴘᴘʟʏ ᴛʜᴇ ɴᴇᴡ ᴠᴀʟᴜᴇ.</i></blockquote>"""

TX_REQ_HOME = """<blockquote><tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> <b>ʀᴇǫᴜɪʀᴇᴍᴇɴᴛꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ɪ ᴅᴇᴛᴇᴄᴛ ɪᴍᴘᴏʀᴛꜱ ᴀɴᴅ ɪɴꜱᴛᴀʟʟ ᴛʜᴇᴍ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ᴏɴ ᴜᴘʟᴏᴀᴅ.
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> <code>/req bot.py</code> — ʀᴇꜱᴄᴀɴ ᴀɴᴅ ɪɴꜱᴛᴀʟʟ ᴍɪꜱꜱɪɴɢ ᴍᴏᴅᴜʟᴇꜱ
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> <code>/req bot.py flask requests</code> — ɪɴꜱᴛᴀʟʟ ᴇxᴀᴄᴛ ᴘᴀᴄᴋᴀɢᴇꜱ
<b>────────────────────</b>
{list}</blockquote>"""

TX_RES_HOME = """<blockquote><tg-emoji emoji-id="5445146408153806223">📊</tg-emoji> <b>ʀᴇꜱᴏᴜʀᴄᴇ ᴜꜱᴀɢᴇ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ʟɪᴠᴇ ᴄᴘᴜ ᴀɴᴅ ʀᴀᴍ ᴘᴇʀ ʀᴜɴɴɪɴɢ ʙᴏᴛ, ꜱᴀᴍᴘʟᴇᴅ ʀɪɢʜᴛ ɴᴏᴡ.
<b>────────────────────</b>
{rows}</blockquote>"""

TX_RES_ROW = """<blockquote><tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> <code>{name}</code>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴄᴘᴜ: <b>{cpu}%</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʀᴀᴍ: <b>{ram}</b>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴛʜʀᴇᴀᴅꜱ: <b>{threads}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴜᴘᴛɪᴍᴇ: <b>{uptime}</b></blockquote>"""

TX_LOGS_HOME = """<blockquote><tg-emoji emoji-id="5447448489149625830">📡</tg-emoji> <b>ʟɪᴠᴇ ʟᴏɢꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴘɪᴄᴋ ᴀ ʙᴏᴛ ʙᴇʟᴏᴡ, ᴏʀ ᴛʏᴘᴇ <code>logs filename.py</code>.
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> ᴘʀᴇꜱꜱ ʀᴇꜰʀᴇꜱʜ ᴛᴏ ᴘᴜʟʟ ᴛʜᴇ ɴᴇᴡᴇꜱᴛ ʟɪɴᴇꜱ.
<b>────────────────────</b>
{list}</blockquote>"""

TX_LOGS_HEAD = """<blockquote><tg-emoji emoji-id="5447421246172069841">📄</tg-emoji> <b>ʟᴏɢ ᴛᴀɪʟ</b> — <code>{name}</code>
<b>────────────────────</b>
<pre>{body}</pre></blockquote>"""

TX_LOGS_EMPTY = """<blockquote><tg-emoji emoji-id="5447421246172069841">📄</tg-emoji> <b>ɴᴏ ᴏᴜᴛᴘᴜᴛ ʏᴇᴛ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴛʜɪꜱ ʙᴏᴛ ʜᴀꜱ ɴᴏᴛ ᴘʀɪɴᴛᴇᴅ ᴀɴʏᴛʜɪɴɢ.</blockquote>"""

TX_RESTART_HOME = """<blockquote><tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> <b>ʀᴇꜱᴛᴀʀᴛ ᴄᴏɴᴛʀᴏʟ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ʀᴇꜱᴛᴀʀᴛ ᴀ ꜱɪɴɢʟᴇ ʙᴏᴛ ᴏʀ ᴇᴠᴇʀʏ ᴀᴘᴘʀᴏᴠᴇᴅ ʙᴏᴛ ᴀᴛ ᴏɴᴄᴇ.
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> ᴀᴜᴛᴏ ʀᴇꜱᴛᴀʀᴛ: <b>{auto}</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʀᴇꜱᴛᴀʀᴛꜱ ᴘᴇʀꜰᴏʀᴍᴇᴅ: <b>{count}</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʟᴀꜱᴛ ʀᴇꜱᴛᴀʀᴛ: <b>{last}</b>
<b>────────────────────</b>
{list}</blockquote>"""

TX_MONITOR_HOME = """<blockquote><tg-emoji emoji-id="5212982655343141065">🛡</tg-emoji> <b>ᴜᴘᴛɪᴍᴇ ᴍᴏɴɪᴛᴏʀ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ɪ ᴄʜᴇᴄᴋ ᴇᴠᴇʀʏ ʀᴜɴɴɪɴɢ ʙᴏᴛ ᴇᴠᴇʀʏ 30 ꜱᴇᴄᴏɴᴅꜱ ᴀɴᴅ ᴀʟᴇʀᴛ ʏᴏᴜ ɪꜰ ᴏɴᴇ ᴅɪᴇꜱ.
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> ᴍᴏɴɪᴛᴏʀ: <b>{state}</b>
<tg-emoji emoji-id="5215287197355221211">🔔</tg-emoji> ᴀʟᴇʀᴛꜱ ꜱᴇɴᴛ: <b>{alerts}</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʜᴇᴀʟᴛʜʏ: <b>{up}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴅᴏᴡɴ: <b>{down}</b>
<b>────────────────────</b>
{rows}</blockquote>"""

TX_DEPLOY_HOME = """<blockquote><tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> <b>ᴅᴇᴘʟᴏʏ ꜰʀᴏᴍ ɢɪᴛʜᴜʙ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5352815688010441881">🐙</tg-emoji> ꜱᴇɴᴅ ᴀ ʀᴇᴘᴏ ʟɪᴋᴇ <code>owner/repo</code> ᴏʀ ᴀ ꜰᴜʟʟ ᴜʀʟ.
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> ɪ ᴅᴏᴡɴʟᴏᴀᴅ ᴛʜᴇ ᴢɪᴘ, ᴇxᴛʀᴀᴄᴛ ɪᴛ, ɪɴꜱᴛᴀʟʟ ᴅᴇᴘꜱ ᴀɴᴅ ꜱᴛᴀʀᴛ ᴛʜᴇ ᴍᴀɪɴ ꜰɪʟᴇ.
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> <i>ᴘᴜʙʟɪᴄ ʀᴇᴘᴏꜱɪᴛᴏʀɪᴇꜱ ᴏɴʟʏ.</i></blockquote>"""

TX_DEPLOY_OK = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ʀᴇᴘᴏ ᴅᴇᴘʟᴏʏᴇᴅ</b>
<tg-emoji emoji-id="5352815688010441881">🐙</tg-emoji> ʀᴇᴘᴏ: <b>{repo}</b>
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ꜰɪʟᴇꜱ ᴇxᴛʀᴀᴄᴛᴇᴅ: <b>{files}</b>
<tg-emoji emoji-id="6305416769720816837">📦</tg-emoji> ᴅᴇᴘᴇɴᴅᴇɴᴄɪᴇꜱ: <b>{deps}</b>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ꜱᴛᴀʀᴛᴇᴅ: <code>{main}</code></blockquote>"""

TX_BACKUP_OK = """<blockquote><tg-emoji emoji-id="5215684705168401226">💾</tg-emoji> <b>ʙᴀᴄᴋᴜᴘ ʀᴇᴀᴅʏ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ꜰɪʟᴇꜱ: <b>{count}</b>
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ꜱɪᴢᴇ: <b>{size}</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ᴋᴇᴇᴘ ᴛʜɪꜱ ᴢɪᴘ ꜱᴀꜰᴇ, ɪᴛ ᴄᴏɴᴛᴀɪɴꜱ ʏᴏᴜʀ ʙᴏᴛꜱ ᴀɴᴅ ᴇɴᴠ ᴠᴀʀꜱ.</i></blockquote>"""

TX_EDIT_HOME = """<blockquote><tg-emoji emoji-id="5204385612580275166">✏️</tg-emoji> <b>ꜰɪʟᴇ ᴇᴅɪᴛᴏʀ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴠɪᴇᴡ ᴀ ꜰɪʟᴇ, ᴏʀ ʀᴇᴘʟᴀᴄᴇ ᴀ ʙʟᴏᴄᴋ ᴏꜰ ᴛᴇxᴛ ɪɴꜱɪᴅᴇ ɪᴛ.
<tg-emoji emoji-id="5316697989463418930">👀</tg-emoji> <code>/edit bot.py</code> — ꜱʜᴏᴡ ᴛʜᴇ ꜰɪʀꜱᴛ 60 ʟɪɴᴇꜱ
<tg-emoji emoji-id="5204385612580275166">✏️</tg-emoji> <code>/edit bot.py old =&gt; new</code> — ʀᴇᴘʟᴀᴄᴇ ᴛᴇxᴛ
<tg-emoji emoji-id="5215684705168401226">💾</tg-emoji> ᴄʜᴀɴɢᴇꜱ ᴀʀᴇ ꜱᴀᴠᴇᴅ ᴀɴᴅ ᴛʜᴇ ʙᴏᴛ ɪꜱ ʀᴇꜱᴛᴀʀᴛᴇᴅ.
<b>────────────────────</b>
{list}</blockquote>"""

TX_EDIT_VIEW = """<blockquote><tg-emoji emoji-id="5204385612580275166">✏️</tg-emoji> <b>ꜰɪʟᴇ ᴠɪᴇᴡ</b> — <code>{name}</code>
<b>────────────────────</b>
<pre>{body}</pre></blockquote>"""

TX_EDIT_OK = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ꜰɪʟᴇ ᴘᴀᴛᴄʜᴇᴅ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> <code>{name}</code>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʀᴇᴘʟᴀᴄᴇᴍᴇɴᴛꜱ: <b>{n}</b>
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> ʙᴏᴛ ʀᴇꜱᴛᴀʀᴛᴇᴅ.</blockquote>"""

TX_CRASH_HOME = """<blockquote><tg-emoji emoji-id="5444856076954520455">🧾</tg-emoji> <b>ᴄʀᴀꜱʜ ʀᴇᴘᴏʀᴛꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ʟᴀꜱᴛ ᴇxɪᴛ ᴄᴏᴅᴇ ᴀɴᴅ ᴇʀʀᴏʀ ʟɪɴᴇ ꜰᴏʀ ᴇᴀᴄʜ ʙᴏᴛ ᴛʜᴀᴛ ꜱᴛᴏᴘᴘᴇᴅ.
<b>────────────────────</b>
{rows}</blockquote>"""

TX_CRASH_ROW = """<blockquote><tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> <code>{name}</code>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴇxɪᴛ: <b>{code}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ᴀᴛ: <b>{when}</b>
    <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <code>{err}</code></blockquote>"""

TX_PLAN = """<blockquote><tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> <b>ᴘʟᴀɴꜱ ᴀɴᴅ ʟɪᴍɪᴛꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> ꜰʀᴇᴇ — <b>2</b> ʙᴏᴛꜱ, ꜱʜᴀʀᴇᴅ ᴄᴘᴜ, 24ʜ ʟᴏɢꜱ
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ᴘʀᴇᴍɪᴜᴍ — <b>20</b> ʙᴏᴛꜱ, ᴘʀɪᴏʀɪᴛʏ ᴄᴘᴜ, 7ᴅ ʟᴏɢꜱ, ᴀᴜᴛᴏ ʀᴇꜱᴛᴀʀᴛ
<tg-emoji emoji-id="6305183965313503935">💎</tg-emoji> ᴏᴡɴᴇʀ — <b>ᴜɴʟɪᴍɪᴛᴇᴅ</b> ᴇᴠᴇʀʏᴛʜɪɴɢ
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6307650135534866236">📈</tg-emoji> ʏᴏᴜʀ ʀᴀɴᴋ: <b>{rank}</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ʏᴏᴜʀ ꜱʟᴏᴛꜱ: <b>{limit}</b>
<tg-emoji emoji-id="5805429164253123352">🕐</tg-emoji> ᴇxᴘɪʀʏ: <b>{exp}</b>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5445276884965291212">🎧</tg-emoji> ᴜᴘɢʀᴀᴅᴇ: @ᴜʙᴀɪᴅᴜʟʟᴀʜxᴠᴇʀꜱᴇ</blockquote>"""

TX_REF = """<blockquote><tg-emoji emoji-id="5377599075237502153">🎟</tg-emoji> <b>ʀᴇꜰᴇʀʀᴀʟ ᴘʀᴏɢʀᴀᴍ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5213427596775137448">🔗</tg-emoji> ʏᴏᴜʀ ʟɪɴᴋ: <code>https://t.me/{bot}?start=ref{uid}</code>
<tg-emoji emoji-id="5372926953978341366">👥</tg-emoji> ɪɴᴠɪᴛᴇᴅ: <b>{count}</b>
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ʀᴇᴡᴀʀᴅ: <b>+1 ʙᴏᴛ ꜱʟᴏᴛ ᴘᴇʀ 3 ɪɴᴠɪᴛᴇꜱ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ꜱʜᴀʀᴇ ᴛʜᴇ ʟɪɴᴋ, ʙᴏᴛʜ ꜱɪᴅᴇꜱ ɢᴇᴛ ʀᴇᴡᴀʀᴅᴇᴅ.</i></blockquote>"""

TX_TERM_HOME = """<blockquote><tg-emoji emoji-id="5447607759421863856">🖥</tg-emoji> <b>ᴛᴇʀᴍɪɴᴀʟ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5447381715293074599">⚠️</tg-emoji> <b>ᴏᴡɴᴇʀ ᴏɴʟʏ.</b> ᴄᴏᴍᴍᴀɴᴅꜱ ʀᴜɴ ɪɴꜱɪᴅᴇ ᴛʜᴇ ꜱᴀɴᴅʙᴏx.
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴛʏᴘᴇ <code>/term ls -la</code> ᴏʀ <code>/term pip list</code></blockquote>"""

TX_TERM_OUT = """<blockquote><tg-emoji emoji-id="5447607759421863856">🖥</tg-emoji> <b>ᴛᴇʀᴍɪɴᴀʟ ᴏᴜᴛᴘᴜᴛ</b>
<b>────────────────────</b>
<pre>{body}</pre></blockquote>"""

TX_ADMIN = """<blockquote><tg-emoji emoji-id="6305523473888318717">⚙️</tg-emoji> <b>ᴏᴡɴᴇʀ ᴄᴏɴꜱᴏʟᴇ</b> <tg-emoji emoji-id="5467406098367521267">👑</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5372926953978341366">👥</tg-emoji> ᴜꜱᴇʀꜱ: <b>{users}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ꜰɪʟᴇꜱ: <b>{files}</b>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ʀᴜɴɴɪɴɢ: <b>{running}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʟᴏᴄᴋ: <b>{lock}</b>
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ᴀᴅᴍɪɴꜱ: <code>{admins}</code>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5204307238017056642">📢</tg-emoji> <code>/broadcast text</code> — ᴍᴇꜱꜱᴀɢᴇ ᴇᴠᴇʀʏ ᴜꜱᴇʀ
<tg-emoji emoji-id="5213334683747622442">➕</tg-emoji> <code>addadmin id</code> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <tg-emoji emoji-id="6307665627481903641">➖</tg-emoji> <code>removeadmin id</code>
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> <code>addsub id days</code> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <code>checksub id</code>
<tg-emoji emoji-id="5212922083419364493">🔒</tg-emoji> <code>lock</code> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <tg-emoji emoji-id="5213045757002654128">🔓</tg-emoji> <code>unlock</code>
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> <code>runall</code> — ꜱᴛᴀʀᴛ ᴇᴠᴇʀʏ ᴀᴘᴘʀᴏᴠᴇᴅ ʙᴏᴛ
<tg-emoji emoji-id="6307650135534866236">📈</tg-emoji> <code>/stats</code> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <tg-emoji emoji-id="5215287197355221211">🔔</tg-emoji> <code>/test</code></blockquote>"""

TX_APPROVAL = """<blockquote><tg-emoji emoji-id="5215287197355221211">🔔</tg-emoji> <b>ɴᴇᴡ ᴜᴘʟᴏᴀᴅ ᴡᴀɪᴛɪɴɢ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> ᴜꜱᴇʀ: <b>{uname}</b>
<tg-emoji emoji-id="5888781182249738113">🆔</tg-emoji> ɪᴅ: <code>{uid}</code>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ꜰɪʟᴇ: <code>{fname}</code>
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ꜱɪᴢᴇ: <b>{size}</b>
<tg-emoji emoji-id="5431376038628171216">💻</tg-emoji> ᴛʏᴘᴇ: <b>{ftype}</b>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴀᴘᴘʀᴏᴠᴇ ᴛᴏ ᴅᴇᴘʟᴏʏ ɪᴛ, ʀᴇᴊᴇᴄᴛ ᴛᴏ ᴅɪꜱᴄᴀʀᴅ.</blockquote>"""

TX_APPROVED = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ᴀᴘᴘʀᴏᴠᴇᴅ ᴀɴᴅ ᴅᴇᴘʟᴏʏᴇᴅ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> <code>{name}</code>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ɪᴛ ɪꜱ ꜱᴛᴀʀᴛɪɴɢ ɴᴏᴡ. ᴜꜱᴇ <code>logs {name}</code> ᴛᴏ ᴡᴀᴛᴄʜ ᴏᴜᴛᴘᴜᴛ.</blockquote>"""

TX_REJECTED = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <b>ᴜᴘʟᴏᴀᴅ ʀᴇᴊᴇᴄᴛᴇᴅ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> <code>{name}</code>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ʀᴇᴀꜱᴏɴ: ᴀᴅᴍɪɴ ᴅᴇᴄɪꜱɪᴏɴ</blockquote>"""

TX_REVIEW = """<blockquote><tg-emoji emoji-id="5444989577422993015">🔍</tg-emoji> <b>ᴀɪ ᴀᴜᴛᴏ ʀᴇᴠɪᴇᴡ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> <code>{name}</code>
<b>────────────────────</b>
{body}</blockquote>"""

TX_BROADCAST_START = """<blockquote><tg-emoji emoji-id="5204307238017056642">📢</tg-emoji> <b>ʙʀᴏᴀᴅᴄᴀꜱᴛ ꜱᴛᴀʀᴛᴇᴅ</b>
<tg-emoji emoji-id="5372926953978341366">👥</tg-emoji> ᴛᴀʀɢᴇᴛꜱ: <b>{total}</b></blockquote>"""

TX_BROADCAST_DONE = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ʙʀᴏᴀᴅᴄᴀꜱᴛ ꜰɪɴɪꜱʜᴇᴅ</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ꜱᴇɴᴛ: <b>{sent}</b>
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ꜰᴀɪʟᴇᴅ: <b>{failed}</b>
<tg-emoji emoji-id="5805429164253123352">🕐</tg-emoji> ᴛᴏᴏᴋ: <b>{secs}ꜱ</b></blockquote>"""

TX_TEST = """<blockquote><tg-emoji emoji-id="5215287197355221211">🔔</tg-emoji> <b>ᴘʀᴇᴍɪᴜᴍ ᴛᴇꜱᴛ ᴄᴀʀᴅ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> ʙᴏᴛ: <b>@{username}</b>
<tg-emoji emoji-id="5888781182249738113">🆔</tg-emoji> ʙᴏᴛ ɪᴅ: <code>{botid}</code>
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ᴏᴡɴᴇʀ: <code>{owner}</code>
<tg-emoji emoji-id="6305523473888318717">⚙️</tg-emoji> ᴠᴇʀꜱɪᴏɴ: <b>{version}</b>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ᴘᴏʟʟɪɴɢ: <b>ᴀᴄᴛɪᴠᴇ</b>
<tg-emoji emoji-id="5372926953978341366">👥</tg-emoji> ᴜꜱᴇʀꜱ: <b>{users}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> ꜰɪʟᴇꜱ: <b>{files}</b>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ʀᴜɴɴɪɴɢ: <b>{running}</b> <tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> <tg-emoji emoji-id="5212922083419364493">🔒</tg-emoji> ʟᴏᴄᴋ: <b>{lock}</b>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5190405730254995428">✨</tg-emoji> ᴇᴍᴏᴊɪ ᴄʜᴇᴄᴋ: <tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <tg-emoji emoji-id="5447381715293074599">⚠️</tg-emoji> <tg-emoji emoji-id="6242059044257797959">⚡</tg-emoji> <tg-emoji emoji-id="5213049150026818687">🔥</tg-emoji> <tg-emoji emoji-id="6010193314932855525">⭐</tg-emoji> <tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> <tg-emoji emoji-id="6305183965313503935">💎</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5805429164253123352">🕐</tg-emoji> <code>{time}</code>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ɪꜰ ᴇᴠᴇʀʏ ɪᴄᴏɴ ᴀʙᴏᴠᴇ ɪꜱ ᴀɴɪᴍᴀᴛᴇᴅ, ᴛʜᴇ ᴘʀᴇᴍɪᴜᴍ ᴍᴀᴘ ɪꜱ ᴘᴇʀꜰᴇᴄᴛ.</i></blockquote>"""

TX_ID = """<blockquote><tg-emoji emoji-id="5888781182249738113">🆔</tg-emoji> <b>ɪᴅᴇɴᴛɪᴛʏ</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> ɴᴀᴍᴇ: <b>{name}</b>
<tg-emoji emoji-id="5888781182249738113">🆔</tg-emoji> ᴜꜱᴇʀ ɪᴅ: <code>{uid}</code>
<tg-emoji emoji-id="6305124565915799541">📧</tg-emoji> ᴜꜱᴇʀɴᴀᴍᴇ: {uname}
<tg-emoji emoji-id="5467406098367521267">👑</tg-emoji> ʀᴀɴᴋ: <b>{rank}</b>
<tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> ʙᴏᴛ: <b>@{botname}</b></blockquote>"""

TX_LOCKED = """<blockquote><tg-emoji emoji-id="5212922083419364493">🔒</tg-emoji> <b>ʙᴏᴛ ɪꜱ ʟᴏᴄᴋᴇᴅ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴏɴʟʏ ᴛʜᴇ ᴏᴡɴᴇʀ ᴄᴀɴ ᴜꜱᴇ ɪᴛ ʀɪɢʜᴛ ɴᴏᴡ.</blockquote>"""

TX_NOT_ADMIN = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <b>ᴏᴡɴᴇʀ ᴏɴʟʏ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴛʜɪꜱ ᴀᴄᴛɪᴏɴ ɪꜱ ʀᴇꜱᴛʀɪᴄᴛᴇᴅ.</blockquote>"""

TX_CANCEL = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <b>ᴄᴀɴᴄᴇʟʟᴇᴅ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ɴᴏᴛʜɪɴɢ ᴡᴀꜱ ᴄʜᴀɴɢᴇᴅ.</blockquote>"""

TX_UNKNOWN = """<blockquote><tg-emoji emoji-id="5447381715293074599">⚠️</tg-emoji> <b>ɪ ᴅɪᴅ ɴᴏᴛ ᴄᴀᴛᴄʜ ᴛʜᴀᴛ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ꜱᴇɴᴅ <code>/menu</code> ᴛᴏ ꜱᴇᴇ ᴇᴠᴇʀʏᴛʜɪɴɢ ɪ ᴄᴀɴ ᴅᴏ.</blockquote>"""

TX_ERROR = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <b>ꜱᴏᴍᴇᴛʜɪɴɢ ʙʀᴏᴋᴇ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <code>{err}</code></blockquote>"""

TX_AI_HOME = """<blockquote><tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> <b>ᴀɪ ᴄᴏᴅᴇ ꜱᴛᴜᴅɪᴏ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="5431376038628171216">💻</tg-emoji> ɢᴇɴᴇʀᴀᴛᴇ — ᴅᴇꜱᴄʀɪʙᴇ ᴀɴ ᴀᴘᴘ, ɢᴇᴛ ꜰᴜʟʟ ᴄᴏᴅᴇ
<tg-emoji emoji-id="5803023402746781504">🔧</tg-emoji> ꜰɪx — ʀᴇᴘʟʏ ᴛᴏ ᴀ ꜰɪʟᴇ ᴡɪᴛʜ ᴛʜᴇ ᴇʀʀᴏʀ
<tg-emoji emoji-id="5444989577422993015">🔍</tg-emoji> ʀᴇᴠɪᴇᴡ — ꜱᴇᴄᴜʀɪᴛʏ ᴀɴᴅ ǫᴜᴀʟɪᴛʏ ᴀᴜᴅɪᴛ
<tg-emoji emoji-id="5863854008107539809">📘</tg-emoji> ᴇxᴘʟᴀɪɴ — ʟɪɴᴇ ʙʏ ʟɪɴᴇ ᴡᴀʟᴋᴛʜʀᴏᴜɢʜ
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> ᴄᴏɴᴠᴇʀᴛ — ᴘʏᴛʜᴏɴ ᴛᴏ ɴᴏᴅᴇ ᴏʀ ʙᴀᴄᴋ
<b>━━━━━━━━━━━━━━━━━━</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴋᴇʏʟᴇꜱꜱ ᴘᴜʙʟɪᴄ ᴀɪ ᴇɴᴅᴘᴏɪɴᴛ, ꜱᴏ ɪᴛ ᴀʟᴡᴀʏꜱ ᴡᴏʀᴋꜱ.
<tg-emoji emoji-id="5447381715293074599">⚠️</tg-emoji> <i>ᴀʟᴡᴀʏꜱ ᴛᴇꜱᴛ ɢᴇɴᴇʀᴀᴛᴇᴅ ᴄᴏᴅᴇ ʙᴇꜰᴏʀᴇ ᴅᴇᴘʟᴏʏɪɴɢ.</i></blockquote>"""

TX_AI_ASK = """<blockquote><tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> <b>{mode}</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> {hint}
<tg-emoji emoji-id="5204385612580275166">✏️</tg-emoji> <i>ꜱᴇɴᴅ ɪᴛ ᴀꜱ ʏᴏᴜʀ ɴᴇxᴛ ᴍᴇꜱꜱᴀɢᴇ. ᴛʏᴘᴇ /ᴄᴀɴᴄᴇʟ ᴛᴏ ᴀʙᴏʀᴛ.</i></blockquote>"""

TX_AI_WORK = """<blockquote><tg-emoji emoji-id="5451732530048802485">⏳</tg-emoji> <b>ᴀɪ ɪꜱ ᴛʜɪɴᴋɪɴɢ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴍᴏᴅᴇʟ: <code>{model}</code>
<tg-emoji emoji-id="5805429164253123352">🕐</tg-emoji> <i>ᴛʜɪꜱ ᴜꜱᴜᴀʟʟʏ ᴛᴀᴋᴇꜱ 10 ᴛᴏ 40 ꜱᴇᴄᴏɴᴅꜱ.</i></blockquote>"""

TX_AI_RESULT = """<blockquote><tg-emoji emoji-id="6305392357126705631">🤖</tg-emoji> <b>ᴀɪ ʀᴇꜱᴜʟᴛ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
{body}</blockquote>"""

TX_AI_FAIL = """<blockquote><tg-emoji emoji-id="6305371560895059256">❌</tg-emoji> <b>ᴀɪ ʀᴇǫᴜᴇꜱᴛ ꜰᴀɪʟᴇᴅ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ʀᴇᴀꜱᴏɴ: <code>{err}</code>
<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> <i>ᴛʀʏ ᴀɢᴀɪɴ ɪɴ ᴀ ꜰᴇᴡ ꜱᴇᴄᴏɴᴅꜱ.</i></blockquote>"""

TX_AI_SAVED = """<blockquote><tg-emoji emoji-id="5213395028038132311">✅</tg-emoji> <b>ᴄᴏᴅᴇ ꜱᴀᴠᴇᴅ</b>
<tg-emoji emoji-id="5447389837076231920">📁</tg-emoji> <code>{name}</code>
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ʟᴏᴄᴀᴛɪᴏɴ: <code>upload_bots/{uid}/</code>
<tg-emoji emoji-id="6305567793655846316">▶️</tg-emoji> ʀᴜɴ ɪᴛ ᴡɪᴛʜ <code>run {name}</code></blockquote>"""

TX_SUPPORT = """<blockquote><tg-emoji emoji-id="5445276884965291212">🎧</tg-emoji> <b>ᴄᴏɴᴛᴀᴄᴛ ᴏᴡɴᴇʀ</b>
<tg-emoji emoji-id="6305567931094799326">👤</tg-emoji> @ᴜʙᴀɪᴅᴜʟʟᴀʜxᴠᴇʀꜱᴇ
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ʀᴇᴘʟʏ ᴛɪᴍᴇ ɪꜱ ᴜꜱᴜᴀʟʟʏ ᴜɴᴅᴇʀ ᴀɴ ʜᴏᴜʀ.</i></blockquote>"""

TX_MAINT = """<blockquote><tg-emoji emoji-id="6305523473888318717">⚙️</tg-emoji> <b>ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ᴛʜɪꜱ ꜰᴇᴀᴛᴜʀᴇ ɪꜱ ᴡᴀʀᴍɪɴɢ ᴜᴘ, ᴛʀʏ ᴀɢᴀɪɴ ꜱʜᴏʀᴛʟʏ.</blockquote>"""

TX_GITHUB_HOME = """<blockquote><tg-emoji emoji-id="5352815688010441881">🐙</tg-emoji> <b>ɢɪᴛʜᴜʙ ɪᴍᴘᴏʀᴛᴇʀ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5438365861679213990">🧬</tg-emoji> ꜱᴇɴᴅ ᴀɴʏ ᴘᴜʙʟɪᴄ ʀᴇᴘᴏ ᴀꜱ <code>owner/repo</code>
<tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> ɪᴛ ɪꜱ ᴅᴏᴡɴʟᴏᴀᴅᴇᴅ, ᴅᴇᴘᴇɴᴅᴇɴᴄɪᴇꜱ ɪɴꜱᴛᴀʟʟᴇᴅ ᴀɴᴅ ꜱᴛᴀʀᴛᴇᴅ
<tg-emoji emoji-id="5237799019329105246">🧠</tg-emoji> ᴀɪ ᴛʜᴇɴ ʀᴇᴀᴅꜱ ᴛʜᴇ ʀᴇᴀᴅᴍᴇ ᴀɴᴅ ᴇxᴘʟᴀɪɴꜱ ᴛʜᴇ ᴘʀᴏᴊᴇᴄᴛ
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ᴇxᴀᴍᴘʟᴇ: ᴛᴇʟᴇɢʀᴀᴍᴅᴇꜱᴋᴛᴏᴘ/ᴛᴅᴇꜱᴋᴛᴏᴘ</i></blockquote>"""

TX_GITHUB_RESULT = """<blockquote><tg-emoji emoji-id="5352815688010441881">🐙</tg-emoji> <b>{full_name}</b>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> {desc}
<tg-emoji emoji-id="6242471816384746402">🔹</tg-emoji> ʟᴀɴɢᴜᴀɢᴇ: <b>{lang}</b>
<tg-emoji emoji-id="6010193314932855525">⭐</tg-emoji> ꜱᴛᴀʀꜱ: <b>{stars}</b> <tg-emoji emoji-id="5379609025442759215">🍴</tg-emoji> ꜰᴏʀᴋꜱ: <b>{forks}</b>
<tg-emoji emoji-id="5447282724886839705">📂</tg-emoji> ꜱɪᴢᴇ: <b>{files} ᴋʙ</b>
<b>────────────────────</b>
<b>ꜰɪʟᴇ ᴛʀᴇᴇ</b>
{tree}</blockquote>"""

TX_REVIEW_HOME = """<blockquote><tg-emoji emoji-id="5444989577422993015">🔍</tg-emoji> <b>ᴀᴜᴛᴏ ʀᴇᴠɪᴇᴡ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> ꜱᴛᴀᴛᴇ: <b>{state}</b>
<tg-emoji emoji-id="5212982655343141065">🛡️</tg-emoji> ᴀᴜᴅɪᴛꜱ ᴅᴏɴᴇ: <b>{count}</b>
<tg-emoji emoji-id="5237799019329105246">🧠</tg-emoji> ᴇᴠᴇʀʏ ᴜᴘʟᴏᴀᴅ ɪꜱ ꜱᴄᴀɴɴᴇᴅ ʙʏ ᴀɪ ꜰᴏʀ ꜱᴇᴄʀᴇᴛꜱ, ᴜɴꜱᴀꜰᴇ ᴄᴀʟʟꜱ ᴀɴᴅ ʟᴏɢɪᴄ ʙᴜɢꜱ
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ᴛᴏɢɢʟᴇ ɪᴛ ʙᴇʟᴏᴡ ᴀᴛ ᴀɴʏ ᴛɪᴍᴇ.</i></blockquote>"""

TX_API_HOME = """<blockquote><tg-emoji emoji-id="5447607759421863856">🖥</tg-emoji> <b>ʜᴏꜱᴛɪɴɢ ɪɴᴛᴇɢʀᴀᴛɪᴏɴꜱ</b> <tg-emoji emoji-id="5190405730254995428">✨</tg-emoji>
<b>────────────────────</b>
<tg-emoji emoji-id="5352815688010441881">🐙</tg-emoji> ɢɪᴛʜᴜʙ ɪᴍᴘᴏʀᴛ ᴀɴᴅ ʀᴇᴀᴅᴍᴇ ᴀɪ ꜱᴜᴍᴍᴀʀʏ
<tg-emoji emoji-id="5213073897628378814">🚀</tg-emoji> ᴏɴᴇ ᴄʟɪᴄᴋ ᴅᴇᴘʟᴏʏ ꜰʀᴏᴍ ᴀɴʏ ᴘᴜʙʟɪᴄ ʀᴇᴘᴏꜱɪᴛᴏʀʏ
<tg-emoji emoji-id="5213342328789411020">🗄</tg-emoji> ꜱǫʟɪᴛᴇ ꜱᴛᴏʀᴀɢᴇ, ᴘᴇʀ ᴜꜱᴇʀ ɪꜱᴏʟᴀᴛɪᴏɴ
<tg-emoji emoji-id="5212982655343141065">🛡</tg-emoji> ᴜᴘᴛɪᴍᴇ ᴡᴀᴛᴄʜᴅᴏɢ ᴡɪᴛʜ ᴄʀᴀꜱʜ ʀᴇᴘᴏʀᴛꜱ
<b>────────────────────</b>
<tg-emoji emoji-id="6305440508005062013">ℹ️</tg-emoji> <i>ᴀʟʟ ᴇɴᴅᴘᴏɪɴᴛꜱ ᴀʀᴇ ᴋᴇʏʟᴇꜱꜱ ᴀɴᴅ ʀᴜɴ ɪɴꜱɪᴅᴇ ʏᴏᴜʀ ꜱᴀɴᴅʙᴏx.</i></blockquote>"""

# ── literal message constants (every sentence is hard-coded above) ──────────
T = {
    'welcome': TX_WELCOME, 'help': TX_HELP, 'menu': TX_MENU,
    'upload_prompt': TX_UPLOAD, 'upload_ok': TX_UPLOAD_OK,
    'upload_bad': TX_UPLOAD_BAD, 'limit_hit': TX_LIMIT,
    'files_empty': TX_FILES_EMPTY, 'files_head': TX_FILES_HEAD,
    'file_row': TX_FILE_ROW, 'running': TX_RUNNING, 'stopped': TX_STOPPED,
    'file_actions': TX_FILE_ACTIONS, 'stats': TX_STATS, 'speed': TX_SPEED,
    'ai_home': TX_AI_HOME, 'ai_ask': TX_AI_ASK, 'ai_working': TX_AI_WORK,
    'ai_result': TX_AI_RESULT, 'ai_fail': TX_AI_FAIL, 'ai_saved': TX_AI_SAVED,
    'admin_panel': TX_ADMIN, 'approval_card': TX_APPROVAL,
    'approved_user': TX_APPROVED, 'rejected_user': TX_REJECTED,
    'review_card': TX_REVIEW, 'review_home': TX_REVIEW_HOME,
    'logs_head': TX_LOGS_HEAD, 'logs_empty': TX_LOGS_EMPTY,
    'broadcast_start': TX_BROADCAST_START, 'broadcast_done': TX_BROADCAST_DONE,
    'test_card': TX_TEST, 'id_card': TX_ID, 'locked': TX_LOCKED,
    'not_admin': TX_NOT_ADMIN, 'cancel': TX_CANCEL, 'unknown': TX_UNKNOWN,
    'error': TX_ERROR, 'maintenance': TX_MAINT,
    'restart_home': TX_RESTART_HOME,
    'api_home': TX_API_HOME, 'api_result': TX_AI_RESULT, 'api_fail': TX_AI_FAIL,
    'github_home': TX_GITHUB_HOME, 'github_result': TX_GITHUB_RESULT,
    'env_home': TX_ENV_HOME, 'env_set': TX_ENV_SET, 'req_home': TX_REQ_HOME,
    'res_home': TX_RES_HOME, 'res_row': TX_RES_ROW, 'logs_home': TX_LOGS_HOME,
    'monitor_home': TX_MONITOR_HOME, 'deploy_home': TX_DEPLOY_HOME,
    'deploy_ok': TX_DEPLOY_OK, 'backup_ok': TX_BACKUP_OK,
    'edit_home': TX_EDIT_HOME, 'edit_view': TX_EDIT_VIEW, 'edit_ok': TX_EDIT_OK,
    'crash_home': TX_CRASH_HOME, 'crash_row': TX_CRASH_ROW, 'plan': TX_PLAN,
    'ref': TX_REF, 'term_home': TX_TERM_HOME, 'term_out': TX_TERM_OUT,
    'support': TX_SUPPORT,
}
T['brand'] = '<b>' + sc('QURESHIxOTP CLOUD HOST') + '</b>'
T['tagline'] = '<i>' + sc('premium python · node · ai deployment engine') + '</i>'


def R(tpl, **kw):
    """Render a TEXT template. Accepts both {key} and {{key}} styles."""
    out = tpl
    for k, v in kw.items():
        out = out.replace('{{%s}}' % k, str(v)).replace('{%s}' % k, str(v))
    return out


# ══════════════════════════════════════════════════════════════════
#  SEND ENGINE
# ══════════════════════════════════════════════════════════════════
KB_ONCE = set()          # chats where the persistent reply keyboard was installed
INLINE_TS = {}           # chat -> last time an inline menu message was pushed

# When a user taps an inline button we do NOT want a brand-new message:
# the very next outgoing message for that chat is turned into an edit of
# the message that carried the button. Consumed once per callback.
EDIT_CTX = {}


def _push_reply_kb(chat_id, reply_keyboard):
    """Install the persistent reply keyboard in its own tiny message."""
    try:
        requests.post(f"{API_URL}/sendMessage",
                      data={'chat_id': chat_id,
                            'text': f"{pe('grid')} <b>{sc('keyboard ready')}</b>",
                            'parse_mode': 'HTML',
                            'reply_markup': json.dumps(reply_keyboard)},
                      timeout=30)
        KB_ONCE.add(chat_id)
    except Exception as e:
        logger.error(f"_push_reply_kb: {e}")


def raw_send(chat_id, text, reply_keyboard=None, inline_keyboard=None,
             parse_mode="HTML", disable_preview=True, reply_to=None, uid=None):
    """Send a message.

    Telegram allows only ONE reply_markup per message, so when a caller asks
    for the reply keyboard we install it once (its own small message) and then
    attach the premium inline menu to the real message. That way the user
    always sees BOTH the bottom keyboard and the inline buttons.
    """
    if reply_keyboard is not None and inline_keyboard is None:
        try:
            inline_keyboard = inline_menu_kb(uid)
        except Exception:
            inline_keyboard = None

    # ── button tap: edit the message that carried the button, don't spam ──
    ctx = EDIT_CTX.pop(chat_id, None)
    if ctx:
        res = raw_edit(chat_id, ctx, text, inline_keyboard)
        if res.get('ok'):
            KB_ONCE.add(chat_id)
            return res
        # message too old / unchanged / not editable -> fall through to a send

    if reply_keyboard is not None and chat_id not in KB_ONCE:
        _push_reply_kb(chat_id, reply_keyboard)

    payload = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': parse_mode,
        'link_preview_options': json.dumps({"is_disabled": bool(disable_preview)}),
    }
    if reply_keyboard is not None and inline_keyboard is None:
        payload['reply_markup'] = json.dumps(reply_keyboard)
    if inline_keyboard is not None:
        payload['reply_markup'] = json.dumps(inline_keyboard)
    if reply_to:
        payload['reply_parameters'] = json.dumps({"message_id": reply_to,
                                                  "allow_sending_without_reply": True})
    try:
        r = requests.post(f"{API_URL}/sendMessage", data=payload, timeout=45)
        return r.json()
    except Exception as e:
        logger.error(f"raw_send: {e}")
        return {"ok": False, "description": str(e)}


def raw_edit(chat_id, message_id, text, inline_keyboard=None):
    payload = {'chat_id': chat_id, 'message_id': message_id, 'text': text,
               'parse_mode': 'HTML',
               'link_preview_options': json.dumps({"is_disabled": True})}
    if inline_keyboard is not None:
        payload['reply_markup'] = json.dumps(inline_keyboard)
    try:
        j = requests.post(f"{API_URL}/editMessageText", data=payload, timeout=45).json()
        if not j.get('ok') and 'not modified' in str(j.get('description', '')).lower():
            return {"ok": True, "unchanged": True}
        return j
    except Exception as e:
        return {"ok": False, "description": str(e)}


def answer_cb(cb_id, text="", alert=False):
    try:
        requests.post(f"{API_URL}/answerCallbackQuery",
                      data={'callback_query_id': cb_id, 'text': text,
                            'show_alert': str(bool(alert)).lower()}, timeout=20)
    except Exception:
        pass


def send_file_doc(chat_id, path, caption=""):
    try:
        with open(path, 'rb') as f:
            return requests.post(f"{API_URL}/sendDocument",
                                 data={'chat_id': chat_id, 'caption': caption,
                                       'parse_mode': 'HTML'},
                                 files={'document': (os.path.basename(path), f)},
                                 timeout=180).json()
    except Exception as e:
        return {"ok": False, "description": str(e)}


# ══════════════════════════════════════════════════════════════════
#  KEYBOARDS
#  Reply keyboards support BOTH a premium icon and a colour style,
#  so the main navigation is fully premium + colorful.
#  Inline keyboards cannot render custom emoji labels (Telegram API
#  limitation) — they use clean glyphs while the message body above
#  them stays fully premium.
# ══════════════════════════════════════════════════════════════════
def rbtn(text, emoji_key=None, style=None):
    b = {'text': text}
    if emoji_key and emoji_key in EID:
        b['icon_custom_emoji_id'] = EID[emoji_key]
    if style in ('primary', 'success', 'danger'):
        b['style'] = style
    return b


def ibtn(text, cb=None, url=None, emoji_key=None, style=None):
    """Inline button with premium icon + colour. Telegram keeps both
    icon_custom_emoji_id and style on inline buttons (verified against
    the live Bot API), so inline menus are premium and colorful too."""
    b = {'text': text}
    if url:
        b['url'] = url
    else:
        b['callback_data'] = cb or 'noop'
    if emoji_key and emoji_key in EID:
        b['icon_custom_emoji_id'] = EID[emoji_key]
    if style in ('primary', 'success', 'danger'):
        b['style'] = style
    return b


def kb(rows, resize=True, persistent=True):
    return {'keyboard': rows, 'resize_keyboard': resize,
            'is_persistent': persistent}


def get_main_kb(uid=None):
    uid = uid or 0
    rows = [
        [rbtn(sc('Upload Bot'), 'upload', 'success'),
         rbtn(sc('My Files'), 'folder', 'primary')],
        [rbtn(sc('Env Vars'), 'env', 'primary'),
         rbtn(sc('Requirements'), 'req', 'primary')],
        [rbtn(sc('Resources'), 'res', 'primary'),
         rbtn(sc('Live Logs'), 'live', 'primary')],
        [rbtn(sc('Restart'), 'restart', 'primary'),
         rbtn(sc('Monitor'), 'monitor', 'success')],
        [rbtn(sc('Deploy'), 'deploy', 'success'),
         rbtn(sc('Backup'), 'backup', 'primary')],
        [rbtn(sc('Editor'), 'edit', 'primary'),
         rbtn(sc('Crashes'), 'crash', 'danger')],
        [rbtn(sc('AI Studio'), 'robot', 'primary'),
         rbtn(sc('GitHub'), 'github', 'primary')],
        [rbtn(sc('Statistics'), 'chart', 'primary'),
         rbtn(sc('Speed Test'), 'speed', 'primary')],
        [rbtn(sc('Plans'), 'plan', 'primary'),
         rbtn(sc('Referral'), 'ref', 'primary')],
        [rbtn(sc('Help'), 'book', 'primary'),
         rbtn(sc('Contact Owner'), 'support', 'success')],
    ]
    if is_admin(uid):
        rows.append([rbtn(sc('Owner Console'), 'gear', 'danger'),
                     rbtn(sc('Broadcast'), 'megaphone', 'danger')])
        rows.append([rbtn(sc('Lock Bot'), 'lock', 'danger'),
                     rbtn(sc('Run All'), 'play', 'danger')])
    return kb(rows)


def inline_menu_kb(uid=None):
    """Full inline menu — every slash command has a premium, colorful button."""
    rows = [
        [ibtn(sc('Upload Bot'), 'm:upload', emoji_key='upload', style='success'),
         ibtn(sc('My Files'), 'm:files', emoji_key='folder', style='primary')],
        [ibtn(sc('Env Vars'), 'hx:env', emoji_key='env', style='primary'),
         ibtn(sc('Requirements'), 'hx:req', emoji_key='req', style='primary')],
        [ibtn(sc('Resources'), 'hx:res', emoji_key='res', style='primary'),
         ibtn(sc('Live Logs'), 'hx:logs', emoji_key='live', style='primary')],
        [ibtn(sc('Restart'), 'hx:restart', emoji_key='restart', style='primary'),
         ibtn(sc('Monitor'), 'hx:monitor', emoji_key='monitor', style='success')],
        [ibtn(sc('Deploy'), 'hx:deploy', emoji_key='deploy', style='success'),
         ibtn(sc('Backup'), 'hx:backup', emoji_key='backup', style='primary')],
        [ibtn(sc('Editor'), 'hx:edit', emoji_key='edit', style='primary'),
         ibtn(sc('Crashes'), 'hx:crashes', emoji_key='crash', style='danger')],
        [ibtn(sc('Terminal'), 'hx:term', emoji_key='term', style='danger'),
         ibtn(sc('Ports'), 'hx:port', emoji_key='server', style='primary')],
        [ibtn(sc('Web Panel'), 'hx:web', emoji_key='info', style='success'),
         ibtn(sc('Speed Test'), 'm:speed', emoji_key='speed', style='primary')],
        [ibtn(sc('AI Studio'), 'm:ai', emoji_key='robot', style='primary'),
         ibtn(sc('GitHub'), 'm:github', emoji_key='github', style='primary')],
        [ibtn(sc('Statistics'), 'm:stats', emoji_key='chart', style='primary'),
         ibtn(sc('Auto Review'), 'm:review', emoji_key='review', style='primary')],
        [ibtn(sc('Plans'), 'hx:plan', emoji_key='plan', style='primary'),
         ibtn(sc('Referral'), 'hx:ref', emoji_key='ref', style='primary')],
        [ibtn(sc('Test Card'), 'm:test', emoji_key='sparkle', style='success'),
         ibtn(sc('My ID'), 'm:id', emoji_key='user', style='primary')],
        [ibtn(sc('Help'), 'm:help', emoji_key='book', style='primary'),
         ibtn(sc('Contact Owner'), 'm:support', emoji_key='support', style='success')],
    ]
    if uid and is_admin(uid):
        rows.append([ibtn(sc('Owner Console'), 'm:admin', emoji_key='gear', style='danger'),
                     ibtn(sc('Broadcast'), 'm:broadcast', emoji_key='megaphone', style='danger')])
        rows.append([ibtn(sc('Lock Bot'), 'm:lock', emoji_key='lock', style='danger'),
                     ibtn(sc('Run All'), 'm:runall', emoji_key='play', style='danger')])
    return {'inline_keyboard': rows}


def inline_ai_kb():
    return {'inline_keyboard': [
        [ibtn(sc('Generate'), 'ai:gen', emoji_key='code', style='success'),
         ibtn(sc('Fix Code'), 'ai:fix', emoji_key='fix', style='primary')],
        [ibtn(sc('Review'), 'ai:review', emoji_key='review', style='primary'),
         ibtn(sc('Explain'), 'ai:explain', emoji_key='book', style='primary')],
        [ibtn(sc('Convert'), 'ai:convert', emoji_key='convert', style='primary'),
         ibtn(sc('GitHub'), 'm:github', emoji_key='github', style='primary')],
        [ibtn(sc('Back'), 'm:menu', emoji_key='back', style='danger')],
    ]}


def inline_api_kb():
    return {'inline_keyboard': [
        [ibtn(sc('Cat Fact'), 'api:cat', emoji_key='cat', style='primary'),
         ibtn(sc('Joke'), 'api:joke', emoji_key='joke', style='primary')],
        [ibtn(sc('Quote'), 'api:quote', emoji_key='quote', style='primary'),
         ibtn(sc('Weather'), 'api:weather', emoji_key='weather', style='primary')],
        [ibtn(sc('GitHub'), 'api:github', emoji_key='github', style='primary'),
         ibtn(sc('IP Intel'), 'api:ip', emoji_key='ip', style='primary')],
        [ibtn(sc('Crypto'), 'api:crypto', emoji_key='coin', style='primary'),
         ibtn(sc('Define'), 'api:define', emoji_key='book', style='primary')],
        [ibtn(sc('Back'), 'm:menu', emoji_key='back', style='danger')],
    ]}


def inline_approval_kb(aid):
    return {'inline_keyboard': [
        [ibtn(sc('Approve'), f'ap:a:{aid}', emoji_key='ok', style='success'),
         ibtn(sc('Reject'), f'ap:r:{aid}', emoji_key='no', style='danger')],
    ]}


def inline_file_kb(uid, fname):
    return {'inline_keyboard': [
        [ibtn(sc('Run'), f'f:run:{uid}:{fname}', emoji_key='play', style='success'),
         ibtn(sc('Stop'), f'f:stop:{uid}:{fname}', emoji_key='stop', style='danger')],
        [ibtn(sc('Logs'), f'f:logs:{uid}:{fname}', emoji_key='logs', style='primary'),
         ibtn(sc('Delete'), f'f:del:{uid}:{fname}', emoji_key='trash', style='danger')],
        [ibtn(sc('AI Review'), f'f:rev:{uid}:{fname}', emoji_key='review', style='primary')],
    ]}


# ══════════════════════════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════════════════════════
USER_DATA = {}
FILE_DATA = {}
SUB_DATA = {}
ADMIN_IDS = {OWNER_ID}
SETTINGS = {'locked': False, 'auto_restart': True, 'auto_review': True,
            'restart_count': 0, 'last_restart': '-', 'review_count': 0}
PROCS = {}
PROC_LOCK = threading.Lock()
STATE = {}


def db():
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS users(
            uid INTEGER PRIMARY KEY, name TEXT, uname TEXT,
            joined TEXT, files INTEGER DEFAULT 0)""")
        c.execute("""CREATE TABLE IF NOT EXISTS files(
            id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, fname TEXT,
            ftype TEXT, size INTEGER, status TEXT, added TEXT,
            pid INTEGER DEFAULT 0, auto_restart INTEGER DEFAULT 1)""")
        c.execute("""CREATE TABLE IF NOT EXISTS subs(
            uid INTEGER PRIMARY KEY, expiry TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS admins(uid INTEGER PRIMARY KEY)""")
        c.execute("""CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT)""")
        c.execute("INSERT OR IGNORE INTO admins(uid) VALUES(?)", (OWNER_ID,))
    logger.info("DB OK.")


def load_data():
    global USER_DATA, FILE_DATA, SUB_DATA, ADMIN_IDS, SETTINGS
    with db() as c:
        USER_DATA = {r['uid']: dict(r) for r in c.execute("SELECT * FROM users")}
        FILE_DATA = {}
        for r in c.execute("SELECT * FROM files"):
            FILE_DATA.setdefault(r['uid'], {})[r['fname']] = dict(r)
        SUB_DATA = {r['uid']: r['expiry'] for r in c.execute("SELECT * FROM subs")}
        ADMIN_IDS = {r['uid'] for r in c.execute("SELECT * FROM admins")}
        ADMIN_IDS.add(OWNER_ID)
        for r in c.execute("SELECT k, v FROM settings"):
            if r['k'] in SETTINGS:
                v = r['v']
                if v in ('True', 'False'):
                    v = (v == 'True')
                elif v.isdigit():
                    v = int(v)
                SETTINGS[r['k']] = v
    logger.info(f"Loaded: {len(USER_DATA)} users, {len(ADMIN_IDS)} admins")


def save_setting(k, v):
    SETTINGS[k] = v
    with db() as c:
        c.execute("INSERT OR REPLACE INTO settings(k, v) VALUES(?, ?)", (k, str(v)))


def is_admin(uid):
    return uid == OWNER_ID or uid in ADMIN_IDS


def is_owner(uid):
    return uid == OWNER_ID


def is_subscribed(uid):
    exp = SUB_DATA.get(uid)
    if not exp:
        return False
    try:
        return datetime.fromisoformat(exp) > datetime.now()
    except Exception:
        return False


def rank_of(uid):
    if is_owner(uid):
        return sc('owner')
    if is_admin(uid):
        return sc('admin')
    if is_subscribed(uid):
        return sc('premium')
    return sc('free')


def file_limit(uid):
    if is_owner(uid):
        return '∞'
    if is_admin(uid):
        return ADMIN_LIMIT
    if is_subscribed(uid):
        return SUBSCRIBED_USER_LIMIT
    return FREE_USER_LIMIT


def register_user(uid, name, uname):
    if uid in USER_DATA:
        return
    with db() as c:
        c.execute("INSERT OR REPLACE INTO users(uid, name, uname, joined, files) VALUES(?,?,?,?,?)",
                  (uid, name, uname, datetime.now().isoformat(), 0))
    USER_DATA[uid] = {'uid': uid, 'name': name, 'uname': uname,
                      'joined': datetime.now().isoformat(), 'files': 0}


def user_files(uid):
    return FILE_DATA.get(uid, {})


def user_folder(uid):
    p = os.path.join(UPLOAD_BOTS_DIR, str(uid))
    os.makedirs(p, exist_ok=True)
    return p


def add_file(uid, fname, ftype, size, status='pending'):
    with db() as c:
        c.execute("""INSERT INTO files(uid, fname, ftype, size, status, added, pid, auto_restart)
                     VALUES(?,?,?,?,?,?,0,1)""", (uid, fname, ftype, size, status,
                                                  datetime.now().isoformat()))
        c.execute("UPDATE users SET files = files + 1 WHERE uid = ?", (uid,))
    load_data()


def set_file_status(uid, fname, status, pid=0):
    with db() as c:
        if pid:
            c.execute("UPDATE files SET status=?, pid=? WHERE uid=? AND fname=?",
                      (status, pid, uid, fname))
        else:
            c.execute("UPDATE files SET status=? WHERE uid=? AND fname=?",
                      (status, uid, fname))
    load_data()


def delete_file_db(uid, fname):
    with db() as c:
        c.execute("DELETE FROM files WHERE uid=? AND fname=?", (uid, fname))
        c.execute("UPDATE users SET files = MAX(files - 1, 0) WHERE uid = ?", (uid,))
    load_data()


def add_admin(uid):
    with db() as c:
        c.execute("INSERT OR IGNORE INTO admins(uid) VALUES(?)", (uid,))
    ADMIN_IDS.add(uid)


def del_admin(uid):
    if uid == OWNER_ID:
        return
    with db() as c:
        c.execute("DELETE FROM admins WHERE uid=?", (uid,))
    ADMIN_IDS.discard(uid)


def add_sub(uid, days):
    exp = (datetime.now() + timedelta(days=days)).isoformat()
    with db() as c:
        c.execute("INSERT OR REPLACE INTO subs(uid, expiry) VALUES(?,?)", (uid, exp))
    SUB_DATA[uid] = exp


def del_sub(uid):
    with db() as c:
        c.execute("DELETE FROM subs WHERE uid=?", (uid,))
    SUB_DATA.pop(uid, None)


# ══════════════════════════════════════════════════════════════════
#  AI ENGINE  (keyless public endpoint, with graceful fallbacks)
# ══════════════════════════════════════════════════════════════════
AI_SYSTEM = (
    "You are QURESHIxOTP Code AI, a senior Python and Node.js engineer. "
    "Answer with production-ready code. Use short clean comments. "
    "Never invent APIs. If something is unsafe, say so briefly."
)


def ai_chat(prompt, system=None, timeout=AI_TIMEOUT):
    """Returns (ok, text_or_error)."""
    sys_p = system or AI_SYSTEM
    # 1) OpenAI-compatible endpoint
    try:
        r = requests.post(
            "https://text.pollinations.ai/openai",
            json={"model": AI_MODEL,
                  "messages": [{"role": "system", "content": sys_p},
                               {"role": "user", "content": prompt}]},
            timeout=timeout)
        if r.status_code == 200:
            j = r.json()
            txt = (j.get('choices') or [{}])[0].get('message', {}).get('content', '')
            if txt and txt.strip():
                return True, txt.strip()
    except Exception as e:
        logger.warning(f"ai_chat openai: {e}")
    # 2) plain GET fallback
    try:
        r = requests.get("https://text.pollinations.ai/" + quote(prompt[:1500]),
                         timeout=timeout)
        if r.status_code == 200 and r.text.strip():
            return True, r.text.strip()
    except Exception as e:
        logger.warning(f"ai_chat get: {e}")
    return False, "ai endpoint unreachable"


def extract_code(text):
    """Pull the first fenced code block, else return whole text."""
    m = re.search(r"```[a-zA-Z0-9_+-]*\n(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip()


def guess_filename(text, default='ai_bot.py'):
    m = re.search(r"```([a-zA-Z0-9_+-]*)\n", text)
    lang = (m.group(1).lower() if m else '')
    if lang in ('js', 'javascript', 'node'):
        return 'ai_bot.js'
    if lang in ('py', 'python'):
        return 'ai_bot.py'
    return default


def ai_review_code(code, fname):
    prompt = (
        f"Review this file named {fname}. Reply in this exact structure, max 12 lines:\n"
        "RISK: low|medium|high\n"
        "BUGS: bullet list or none\n"
        "SECRETS: bullet list or none\n"
        "FIX: one short actionable sentence\n\n"
        f"```\n{code[:6000]}\n```"
    )
    return ai_chat(prompt, "You are a strict code security reviewer. Be terse.")


# ══════════════════════════════════════════════════════════════════
#  PUBLIC API HUB  (all keyless)
# ══════════════════════════════════════════════════════════════════
def api_call(kind, arg=''):
    t0 = time.time()
    try:
        if kind == 'cat':
            j = requests.get("https://catfact.ninja/fact", timeout=20).json()
            body = f"{pe('cat')} {esc(j.get('fact', '-'))}"
            title = sc('cat fact')
        elif kind == 'joke':
            j = requests.get("https://official-joke-api.appspot.com/random_joke", timeout=20).json()
            body = f"{pe('joke')} <b>{esc(j.get('setup', '-'))}</b>\n{pe('dot')} {esc(j.get('punchline', '-'))}"
            title = sc('programming joke')
        elif kind == 'quote':
            j = requests.get("https://zenquotes.io/api/random", timeout=20).json()[0]
            body = f"{pe('quote')} <i>{esc(j.get('q', '-'))}</i>\n{pe('dot')} — <b>{esc(j.get('a', '-'))}</b>"
            title = sc('daily quote')
        elif kind == 'weather':
            city = arg or 'delhi'
            g = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                             params={'name': city, 'count': 1}, timeout=20).json()
            if not g.get('results'):
                return False, f"city not found: {city}"
            loc = g['results'][0]
            w = requests.get("https://api.open-meteo.com/v1/forecast",
                             params={'latitude': loc['latitude'], 'longitude': loc['longitude'],
                                     'current': 'temperature_2m,relative_humidity_2m,wind_speed_10m'},
                             timeout=20).json()
            cur = w.get('current', {})
            body = (f"{pe('weather')} <b>{esc(loc['name'])}, {esc(loc.get('country', ''))}</b>\n"
                    f"{pe('dot')} {sc('temp')}: <b>{cur.get('temperature_2m')}°C</b>\n"
                    f"{pe('dot')} {sc('humidity')}: <b>{cur.get('relative_humidity_2m')}%</b>\n"
                    f"{pe('dot')} {sc('wind')}: <b>{cur.get('wind_speed_10m')} km/h</b>")
            title = sc('live weather')
        elif kind == 'github':
            u = arg or 'torvalds'
            j = requests.get(f"https://api.github.com/users/{quote(u)}", timeout=20).json()
            if 'login' not in j:
                return False, "user not found"
            body = (f"{pe('github')} <b>{esc(j['login'])}</b>\n"
                    f"{pe('dot')} {sc('name')}: <b>{esc(j.get('name') or '-')}</b>\n"
                    f"{pe('dot')} {sc('repos')}: <b>{j.get('public_repos')}</b>\n"
                    f"{pe('dot')} {sc('followers')}: <b>{j.get('followers')}</b>\n"
                    f"{pe('dot')} {sc('bio')}: <i>{esc(j.get('bio') or '-')}</i>")
            title = sc('github profile')
        elif kind == 'ip':
            j = requests.get("https://ipapi.co/json/", timeout=20).json()
            body = (f"{pe('globe')} <b>{esc(str(j.get('ip', '-')))}</b>\n"
                    f"{pe('dot')} {sc('city')}: <b>{esc(str(j.get('city', '-')))}</b>\n"
                    f"{pe('dot')} {sc('region')}: <b>{esc(str(j.get('region', '-')))}</b>\n"
                    f"{pe('dot')} {sc('country')}: <b>{esc(str(j.get('country_name', '-')))}</b>\n"
                    f"{pe('dot')} {sc('isp')}: <b>{esc(str(j.get('org', '-')))}</b>")
            title = sc('ip intelligence')
        elif kind == 'crypto':
            coin = (arg or 'bitcoin').lower()
            j = requests.get("https://api.coingecko.com/api/v3/simple/price",
                             params={'ids': coin, 'vs_currencies': 'usd,inr',
                                     'include_24hr_change': 'true'}, timeout=20).json()
            if coin not in j:
                return False, f"coin not found: {coin}"
            d = j[coin]
            body = (f"{pe('coin')} <b>{esc(coin.upper())}</b>\n"
                    f"{pe('dot')} {sc('usd')}: <b>${d.get('usd', '-')}</b>\n"
                    f"{pe('dot')} {sc('inr')}: <b>₹{d.get('inr', '-')}</b>\n"
                    f"{pe('dot')} {sc('24h')}: <b>{round(d.get('usd_24h_change', 0), 2)}%</b>")
            title = sc('crypto price')
        elif kind == 'define':
            w = arg or 'serendipity'
            j = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{quote(w)}",
                             timeout=20).json()
            if not isinstance(j, list):
                return False, "word not found"
            mean = j[0]['meanings'][0]['definitions'][0]
            body = (f"{pe('book')} <b>{esc(w)}</b>\n"
                    f"{pe('dot')} <i>{esc(mean.get('definition', '-'))}</i>\n"
                    f"{pe('dot')} {sc('example')}: {esc(mean.get('example', '-'))}")
            title = sc('dictionary')
        elif kind == 'tr':
            parts = arg.split(' ', 1)
            if len(parts) < 2:
                return False, "usage: /api tr <lang> <text>"
            lang, txt = parts[0], parts[1]
            j = requests.get("https://api.mymemory.translated.net/get",
                             params={'q': txt, 'langpair': f"en|{lang}"}, timeout=25).json()
            body = (f"{pe('translate')} <b>{esc(txt)}</b>\n"
                    f"{pe('dot')} {sc('translated')}: <b>{esc(j['responseData']['translatedText'])}</b>")
            title = sc('translator')
        else:
            return False, "unknown endpoint"
        return True, R(T['api_result'], title=title, body=body,
                      ms=int((time.time() - t0) * 1000))
    except Exception as e:
        return False, R(T['api_fail'], err=esc(str(e)[:200]))


# ══════════════════════════════════════════════════════════════════
#  GITHUB IMPORTER
# ══════════════════════════════════════════════════════════════════
def github_lookup(repo):
    repo = repo.strip().replace('https://github.com/', '').strip('/')
    if repo.endswith('.git'):
        repo = repo[:-4]
    parts = repo.split('/')
    if len(parts) < 2:
        return False, "send owner/repo"
    api = f"https://api.github.com/repos/{parts[0]}/{parts[1]}"
    try:
        j = requests.get(api, timeout=25).json()
        if 'full_name' not in j:
            return False, j.get('message', 'repo not found')
        tree = requests.get(f"{api}/git/trees/{j.get('default_branch', 'main')}?recursive=1",
                            timeout=25).json()
        paths = [t['path'] for t in tree.get('tree', []) if t['type'] == 'blob'][:18]
        tree_txt = "\n".join(f"{pe('dot')} <code>{esc(p)}</code>" for p in paths) or f"{pe('dot')} -"
        body = R(T['github_result'],
                 full_name=esc(j['full_name']),
                 desc=esc(j.get('description') or sc('no description')),
                 lang=esc(j.get('language') or '-'),
                 stars=j.get('stargazers_count', 0),
                 forks=j.get('forks_count', 0),
                 files=j.get('size', 0),
                 tree=tree_txt)
        return True, body
    except Exception as e:
        return False, R(T['api_fail'], err=esc(str(e)[:200]))


def github_fetch_readme(repo):
    repo = repo.strip().replace('https://github.com/', '').strip('/')
    for br in ('main', 'master'):
        try:
            r = requests.get(f"https://raw.githubusercontent.com/{repo}/{br}/README.md", timeout=25)
            if r.status_code == 200:
                return r.text[:4000]
        except Exception:
            pass
    return ''


# ══════════════════════════════════════════════════════════════════
#  PROCESS RUNTIME
# ══════════════════════════════════════════════════════════════════
def log_path(uid, fname):
    return os.path.join(LOG_DIR, f"{uid}_{fname}.log")


def is_running(uid, fname):
    with PROC_LOCK:
        info = PROCS.get((uid, fname))
    if not info:
        return False
    p = info.get('proc')
    return bool(p and p.poll() is None)


def kill_tree(proc):
    try:
        import psutil
        parent = psutil.Process(proc.pid)
        for ch in parent.children(recursive=True):
            try:
                ch.kill()
            except Exception:
                pass
        parent.kill()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def stop_bot(uid, fname):
    with PROC_LOCK:
        info = PROCS.pop((uid, fname), None)
    if not info:
        return False
    kill_tree(info['proc'])
    set_file_status(uid, fname, 'stopped', 0)
    return True


def launch(uid, fname, ftype, chat_id=None, notify=True, attempt=1):
    folder = user_folder(uid)
    path = os.path.join(folder, fname)
    if not os.path.exists(path):
        return False, "file missing"
    if is_running(uid, fname):
        return True, "already running"
    lp = log_path(uid, fname)
    logf = open(lp, 'a', encoding='utf-8', errors='replace')
    logf.write(f"\n===== launch {datetime.now().isoformat()} =====\n")
    logf.flush()
    env = dict(os.environ)
    env['PYTHONUNBUFFERED'] = '1'
    try:
        env.update(hx_env(uid, fname))
    except Exception:
        pass
    try:
        if ftype == 'js':
            cmd = ['node', fname]
        else:
            cmd = [sys.executable, '-u', fname]
        p = subprocess.Popen(cmd, cwd=folder, stdout=logf, stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL, env=env, start_new_session=True)
        with PROC_LOCK:
            PROCS[(uid, fname)] = {'proc': p, 'ftype': ftype, 'started': time.time(),
                                   'chat_id': chat_id, 'log': lp}
        set_file_status(uid, fname, 'running', p.pid)
        logger.info(f"launched {uid}/{fname} pid={p.pid}")
        return True, str(p.pid)
    except Exception as e:
        return False, str(e)


def tail_log(uid, fname, n=3500):
    lp = log_path(uid, fname)
    if not os.path.exists(lp):
        return ''
    try:
        with open(lp, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()[-n:]
    except Exception:
        return ''


def watchdog_loop():
    """Auto restart crashed bots when the feature is enabled."""
    while True:
        time.sleep(20)
        try:
            if not SETTINGS.get('auto_restart'):
                continue
            with PROC_LOCK:
                items = list(PROCS.items())
            for (uid, fname), info in items:
                p = info.get('proc')
                if p and p.poll() is not None:
                    code = p.returncode
                    with PROC_LOCK:
                        PROCS.pop((uid, fname), None)
                    fmeta = user_files(uid).get(fname, {})
                    if fmeta.get('auto_restart', 1):
                        ok, _ = launch(uid, fname, info.get('ftype', 'py'),
                                       info.get('chat_id'), notify=False)
                        if ok:
                            save_setting('restart_count', int(SETTINGS.get('restart_count', 0)) + 1)
                            save_setting('last_restart', datetime.now().strftime('%H:%M:%S'))
                            logger.info(f"auto-restarted {uid}/{fname} after exit {code}")
                            cid = info.get('chat_id')
                            if cid:
                                raw_send(cid, R(
                                    f"{pe('refresh')} <b>{sc('auto restart')}</b>\n"
                                    f"{pe('file')} <code>{esc(fname)}</code>\n"
                                    f"{pe('dot')} {sc('exit code')}: <b>{code}</b>\n"
                                    f"{pe('ok')} {sc('relaunched successfully')}"))
        except Exception as e:
            logger.error(f"watchdog: {e}")


def auto_review_file(uid, fname, chat_id=None):
    if not SETTINGS.get('auto_review'):
        return
    path = os.path.join(user_folder(uid), fname)
    if not os.path.exists(path):
        return
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            code = f.read()[:6000]
    except Exception:
        return
    ok, txt = ai_review_code(code, fname)
    if not ok:
        return
    save_setting('review_count', int(SETTINGS.get('review_count', 0)) + 1)
    card = R(T['review_card'], name=esc(fname), body=esc(txt[:2500]))
    target = OWNER_ID
    raw_send(target, card)
    if chat_id and chat_id != target:
        raw_send(chat_id, card)


# ══════════════════════════════════════════════════════════════════
#  UI FLOWS
# ══════════════════════════════════════════════════════════════════
def send_welcome(chat_id, uid, name, uname):
    register_user(uid, name, uname)
    txt = R(T['welcome'],
            name=esc(name or 'friend'),
            uid=uid,
            rank=rank_of(uid),
            files=len(user_files(uid)),
            limit=file_limit(uid),
            time=datetime.now().strftime('%d %b %Y · %H:%M'))
    raw_send(chat_id, txt, reply_keyboard=get_main_kb(uid), uid=uid,
             inline_keyboard=inline_menu_kb(uid))


def send_menu(chat_id, uid):
    raw_send(chat_id, T['menu'], reply_keyboard=get_main_kb(uid), uid=uid,
             inline_keyboard=inline_menu_kb(uid))


def _unwrap_bq(s):
    """Strip the outer <blockquote> so several templates can share one bubble."""
    return (s or '').replace('<blockquote>', '').replace('</blockquote>', '')


def send_files(chat_id, uid):
    """One single message for the whole file list -> button taps edit it in place."""
    files = user_files(uid)
    if not files:
        raw_send(chat_id, T['files_empty'], reply_keyboard=get_main_kb(uid), uid=uid)
        return
    running = sum(1 for f in files if is_running(uid, f))
    head = _unwrap_bq(R(T['files_head'], uid=uid, count=len(files), running=running))
    rows, kb_rows = [], []
    for i, (fname, meta) in enumerate(files.items(), 1):
        run = is_running(uid, fname)
        status = T['running'] if run else T['stopped']
        size = f"{round((meta.get('size') or 0) / 1024, 1)} KB"
        pid = meta.get('pid') or 0
        up = '-'
        if run:
            try:
                info = PROCS.get((uid, fname)) or {}
                up = hx_uptime(time.time() - info.get('started', time.time()))
            except Exception:
                up = '-'
        rows.append(_unwrap_bq(R(T['file_row'], n=i, name=esc(fname), status=status,
                                 size=size, pid=pid, uptime=up,
                                 restarts=meta.get('restarts', 0))))
        if i <= 8:
            kb_rows.append([
                ibtn(sc('Stop' if run else 'Run'),
                     f"f:{'stop' if run else 'run'}:{uid}:{fname}",
                     emoji_key='stop' if run else 'play',
                     style='danger' if run else 'success'),
                ibtn(sc('Logs'), f'f:logs:{uid}:{fname}', emoji_key='logs', style='primary'),
                ibtn(sc('Del'), f'f:del:{uid}:{fname}', emoji_key='trash', style='danger'),
            ])
    body = head + '\n' + '\n'.join(rows) + '\n' + _unwrap_bq(T['file_actions'])
    kb_rows.append([ibtn(sc('Refresh'), 'm:files', emoji_key='refresh', style='primary'),
                    ibtn(sc('Menu'), 'm:menu', emoji_key='back', style='danger')])
    raw_send(chat_id, '<blockquote>' + body + '</blockquote>',
             inline_keyboard={'inline_keyboard': kb_rows},
             reply_keyboard=get_main_kb(uid), uid=uid)


def send_stats(chat_id, uid):
    import psutil
    try:
        cpu = psutil.cpu_percent(interval=0.4)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        up = int(time.time() - psutil.boot_time())
        uptime = f"{up // 86400}d {(up % 86400) // 3600}h {(up % 3600) // 60}m"
        txt = R(T['stats'], uid=uid, rank=rank_of(uid),
                files=len(user_files(uid)), limit=file_limit(uid),
                running=sum(1 for (u, f) in list(PROCS) if u == uid),
                cpu=round(cpu, 1), ram=round(ram.percent, 1),
                ram_total=f"{round(ram.total / (1024 ** 3), 1)} GB",
                disk=round(disk.percent, 1), uptime=uptime,
                users=len(USER_DATA), procs=len(PROCS))
    except Exception as e:
        txt = R(T['error'], err=esc(str(e)[:150]))
    raw_send(chat_id, txt, reply_keyboard=get_main_kb(uid), uid=uid)


def send_speed(chat_id, uid):
    t0 = time.time()
    try:
        requests.get(f"{API_URL}/getMe", timeout=15)
        api_ms = int((time.time() - t0) * 1000)
    except Exception:
        api_ms = -1
    t0 = time.time()
    try:
        requests.get("https://text.pollinations.ai/ping", timeout=15)
        ai_ms = int((time.time() - t0) * 1000)
    except Exception:
        ai_ms = -1
    t0 = time.time()
    try:
        with db() as c:
            c.execute("SELECT COUNT(*) FROM users").fetchone()
        db_ms = int((time.time() - t0) * 1000)
    except Exception:
        db_ms = -1
    t0 = time.time()
    _ = sum(range(200000))
    sys_ms = int((time.time() - t0) * 1000)
    best = min(x for x in (api_ms, db_ms, sys_ms) if x >= 0) if any(
        x >= 0 for x in (api_ms, db_ms, sys_ms)) else 999
    verdict = sc('blazing fast') if best < 150 else (sc('healthy') if best < 500 else sc('slow'))
    raw_send(chat_id, R(T['speed'], api=api_ms, ai=ai_ms, db=db_ms,
                        sys=sys_ms, verdict=verdict),
             reply_keyboard=get_main_kb(uid), uid=uid)


def send_ai_home(chat_id, uid):
    raw_send(chat_id, T['ai_home'], inline_keyboard=inline_ai_kb())


def send_api_home(chat_id, uid):
    raw_send(chat_id, T['api_home'], inline_keyboard=inline_api_kb())


def send_github_home(chat_id, uid):
    STATE[uid] = {'mode': 'github'}
    raw_send(chat_id, T['github_home'], reply_keyboard=get_main_kb(uid), uid=uid)


def send_restart_home(chat_id, uid):
    st = sc('enabled') if SETTINGS.get('auto_restart') else sc('disabled')
    raw_send(chat_id, R(T['restart_home'], state=st,
                        count=SETTINGS.get('restart_count', 0),
                        last=SETTINGS.get('last_restart', '-')),
             inline_keyboard={'inline_keyboard': [[
                 ibtn(sc('Toggle'), 'set:restart', emoji_key='refresh',
                      style='success' if SETTINGS.get('auto_restart') else 'danger')]]})


def send_review_home(chat_id, uid):
    st = sc('enabled') if SETTINGS.get('auto_review') else sc('disabled')
    raw_send(chat_id, R(T['review_home'], state=st,
                        count=SETTINGS.get('review_count', 0)),
             inline_keyboard={'inline_keyboard': [[
                 ibtn(sc('Toggle'), 'set:review', emoji_key='review',
                      style='success' if SETTINGS.get('auto_review') else 'danger')]]})


def send_admin_panel(chat_id, uid):
    if not is_admin(uid):
        raw_send(chat_id, T['not_admin'], reply_keyboard=get_main_kb(uid), uid=uid)
        return
    total_files = sum(len(v) for v in FILE_DATA.values())
    raw_send(chat_id, R(T['admin_panel'], users=len(USER_DATA), files=total_files,
                        running=len(PROCS),
                        lock=sc('locked') if SETTINGS.get('locked') else sc('open'),
                        admins=', '.join(str(a) for a in sorted(ADMIN_IDS))),
             reply_keyboard=get_main_kb(uid), uid=uid)


def build_test_card():
    try:
        me = requests.get(f"{API_URL}/getMe", timeout=20).json().get('result', {})
    except Exception:
        me = {}
    total_files = sum(len(v) for v in FILE_DATA.values())
    return R(T['test_card'],
             username=esc(me.get('username', 'qureshi_cloudbot')),
             botid=me.get('id', '-'),
             owner=OWNER_ID,
             version=BOT_VERSION,
             users=len(USER_DATA),
             files=total_files,
             lock=sc('locked') if SETTINGS.get('locked') else sc('open'),
             time=datetime.now().strftime('%d %b %Y · %H:%M:%S'))


def send_test_dm(reason='manual'):
    try:
        r = raw_send(OWNER_ID, build_test_card(), reply_keyboard=get_main_kb(OWNER_ID), uid=OWNER_ID)
        logger.info(f"test DM ({reason}): {r.get('ok')} {r.get('description', '')}")
        return r
    except Exception as e:
        logger.error(f"test DM: {e}")
        return {"ok": False}


def heartbeat_loop():
    while True:
        time.sleep(max(5, HEARTBEAT_MINUTES) * 60)
        send_test_dm('heartbeat')


# ══════════════════════════════════════════════════════════════════
#  UPLOAD / APPROVAL
# ══════════════════════════════════════════════════════════════════
def notify_admin_upload(uid, uname, fname, size, ftype):
    card = R(T['approval_card'], uname=esc(uname or 'unknown'), uid=uid,
             fname=esc(fname), size=f"{round(size / 1024, 1)} KB", ftype=ftype)
    for aid in sorted(ADMIN_IDS):
        raw_send(aid, card, inline_keyboard=inline_approval_kb(uid))


def handle_zip(content, zname, message):
    uid = message.from_user.id
    folder = user_folder(uid)
    tmp = tempfile.mkdtemp()
    zpath = os.path.join(tmp, 'archive.zip')
    try:
        with open(zpath, 'wb') as f:
            f.write(content)
        with zipfile.ZipFile(zpath) as z:
            safe = []
            for n in z.namelist():
                target = os.path.realpath(os.path.join(folder, n))
                if not target.startswith(os.path.realpath(folder) + os.sep):
                    continue
                safe.append(n)
            z.extractall(folder, members=safe)
        added = []
        for n in safe:
            if n.endswith(('.py', '.js')) and not n.startswith('__MACOSX'):
                full = os.path.join(folder, n)
                if os.path.isfile(full):
                    ftype = 'js' if n.endswith('.js') else 'py'
                    add_file(uid, n, ftype, os.path.getsize(full), 'pending')
                    added.append(n)
        raw_send(message.chat.id,
                 R(T['upload_ok'], name=esc(zname),
                   size=f"{round(len(content) / 1024, 1)} KB"))
        if added:
            notify_admin_upload(uid, message.from_user.username, ', '.join(added[:5]),
                                len(content), 'zip')
        raw_send(message.chat.id, T['files_empty'] if not added else T['menu'],
                 reply_keyboard=get_main_kb(uid), uid=uid)
    except Exception as e:
        raw_send(message.chat.id, R(T['error'], err=esc(str(e)[:200])))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def handle_doc(message):
    uid = message.from_user.id
    doc = message.document
    fname = doc.file_name or f"file_{int(time.time())}"
    ext = fname.rsplit('.', 1)[-1].lower()
    if ext not in ('py', 'js', 'zip'):
        raw_send(message.chat.id, T['upload_bad'], reply_keyboard=get_main_kb(uid), uid=uid)
        return
    files = user_files(uid)
    lim = file_limit(uid)
    if lim != '∞' and len(files) >= lim:
        raw_send(message.chat.id, R(T['limit_hit'], files=len(files), limit=lim,
                                    sub_limit=SUBSCRIBED_USER_LIMIT),
                 reply_keyboard=get_main_kb(uid), uid=uid)
        return
    try:
        info = requests.get(f"{API_URL}/getFile", params={'file_id': doc.file_id},
                            timeout=30).json()
        if not info.get('ok'):
            raise RuntimeError(info.get('description', 'getFile failed'))
        fp = info['result']['file_path']
        content = requests.get(f"https://api.telegram.org/file/bot{TOKEN}/{fp}",
                               timeout=180).content
    except Exception as e:
        raw_send(message.chat.id, R(T['error'], err=esc(str(e)[:200])))
        return
    if ext == 'zip':
        handle_zip(content, fname, message)
        return
    folder = user_folder(uid)
    with open(os.path.join(folder, fname), 'wb') as f:
        f.write(content)
    add_file(uid, fname, ext, len(content), 'pending')
    raw_send(message.chat.id, R(T['upload_ok'], name=esc(fname),
                                size=f"{round(len(content) / 1024, 1)} KB"),
             reply_keyboard=get_main_kb(uid), uid=uid)
    notify_admin_upload(uid, message.from_user.username, fname, len(content), ext)


def process_approval(action, target_uid, admin_uid, reply_target=None):
    files = user_files(target_uid)
    pending = [f for f, m in files.items() if m.get('status') == 'pending']
    if not pending:
        raw_send(reply_target or admin_uid, f"{pe('info')} {sc('nothing pending')}")
        return
    if action == 'a':
        for fname in pending:
            meta = files[fname]
            set_file_status(target_uid, fname, 'approved')
            ok, pid = launch(target_uid, fname, meta.get('ftype', 'py'), target_uid)
            raw_send(target_uid, R(T['approved_user'], name=esc(fname)))
            threading.Thread(target=auto_review_file,
                             args=(target_uid, fname, target_uid), daemon=True).start()
        raw_send(reply_target or admin_uid,
                 f"{pe('ok')} <b>{sc('approved')}</b> — <code>{len(pending)}</code> {sc('file(s) deployed')}")
    else:
        for fname in pending:
            set_file_status(target_uid, fname, 'rejected')
            raw_send(target_uid, R(T['rejected_user'], name=esc(fname),
                                   reason=sc('admin decision')))
        raw_send(reply_target or admin_uid,
                 f"{pe('no')} <b>{sc('rejected')}</b> — <code>{len(pending)}</code> {sc('file(s)')}")


# ══════════════════════════════════════════════════════════════════
#  COMMANDS
# ══════════════════════════════════════════════════════════════════
@bot.message_handler(commands=['start', 'help'])
def cmd_start(m):
    if m.text.strip().startswith('/help'):
        raw_send(m.chat.id, T['help'], reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id,
                 inline_keyboard=inline_menu_kb(m.from_user.id))
        return
    send_welcome(m.chat.id, m.from_user.id, m.from_user.first_name, m.from_user.username)


@bot.message_handler(commands=['menu'])
def cmd_menu(m):
    send_menu(m.chat.id, m.from_user.id)


@bot.message_handler(commands=['id'])
def cmd_id(m):
    try:
        me = requests.get(f"{API_URL}/getMe", timeout=15).json().get('result', {})
    except Exception:
        me = {}
    raw_send(m.chat.id, R(T['id_card'],
                          name=esc(m.from_user.first_name or '-'),
                          uid=m.from_user.id,
                          uname=('@' + m.from_user.username) if m.from_user.username else '-',
                          rank=rank_of(m.from_user.id),
                          botname=esc(me.get('username', '-'))),
             reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)


@bot.message_handler(commands=['stats'])
def cmd_stats(m):
    send_stats(m.chat.id, m.from_user.id)


@bot.message_handler(commands=['speed'])
def cmd_speed(m):
    send_speed(m.chat.id, m.from_user.id)


@bot.message_handler(commands=['test'])
def cmd_test(m):
    if not is_admin(m.from_user.id):
        raw_send(m.chat.id, T['not_admin'], reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)
        return
    raw_send(m.chat.id, build_test_card(), reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)


@bot.message_handler(commands=['admin'])
def cmd_admin(m):
    send_admin_panel(m.chat.id, m.from_user.id)


@bot.message_handler(commands=['upload'])
def cmd_upload(m):
    raw_send(m.chat.id, T['upload_prompt'], reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)


@bot.message_handler(commands=['files'])
def cmd_files(m):
    send_files(m.chat.id, m.from_user.id)


@bot.message_handler(commands=['ai'])
def cmd_ai(m):
    arg = m.text.partition(' ')[2].strip()
    if arg:
        run_ai(m, 'gen', arg)
    else:
        send_ai_home(m.chat.id, m.from_user.id)


@bot.message_handler(commands=['api'])
def cmd_api(m):
    parts = m.text.partition(' ')[2].strip().split(' ', 1)
    if not parts or not parts[0]:
        send_api_home(m.chat.id, m.from_user.id)
        return
    kind = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ''
    ok, txt = api_call(kind, arg)
    raw_send(m.chat.id, txt, reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)


@bot.message_handler(commands=['github'])
def cmd_github(m):
    arg = m.text.partition(' ')[2].strip()
    if not arg:
        send_github_home(m.chat.id, m.from_user.id)
        return
    ok, txt = github_lookup(arg)
    raw_send(m.chat.id, txt, reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)


@bot.message_handler(commands=['cancel'])
def cmd_cancel(m):
    STATE.pop(m.from_user.id, None)
    raw_send(m.chat.id, T['cancel'], reply_keyboard=get_main_kb(m.from_user.id), uid=m.from_user.id)


# ══════════════════════════════════════════════════════════════════
#  AI EXECUTION
# ══════════════════════════════════════════════════════════════════
AI_PROMPTS = {
    'gen': ("Write a complete, runnable {x}. Include imports, error handling and a short "
            "header comment. Return the full code inside one fenced block."),
    'fix': ("Fix the following code. Explain the bug in one line, then return the corrected "
            "code in one fenced block:\n\n{x}"),
    'review': ("Review this code for bugs, security issues and performance. Use short bullets "
               "with a severity tag. Then give one improved snippet.\n\n{x}"),
    'explain': ("Explain this code to a beginner. Walk through it in short numbered steps, "
                "then list what it outputs.\n\n{x}"),
    'convert': ("Convert this code to {lang}. Keep behaviour identical and return only the "
                "converted code in one fenced block.\n\n{x}"),
}

AI_HINTS = {
    'gen': sc('describe the bot or script you want, e.g. "telegram echo bot with inline buttons"'),
    'fix': sc('reply to a file with /fix, or paste the code and the error'),
    'review': sc('reply to a file with /review, or paste the code'),
    'explain': sc('reply to a file with /explain, or paste the code'),
    'convert': sc('reply to a file and say the target language, e.g. "node"'),
}


def chunk_text(txt, size=3600):
    out, cur = [], ''
    for ln in txt.split('\n'):
        if len(cur) + len(ln) + 1 > size:
            out.append(cur)
            cur = ''
        cur += ln + '\n'
    if cur.strip():
        out.append(cur)
    return out or ['']


def run_ai(m, mode, payload, target_lang='node'):
    uid = m.from_user.id
    raw_send(m.chat.id, R(T['ai_working'], model=AI_MODEL))
    tpl = AI_PROMPTS.get(mode, AI_PROMPTS['gen'])
    prompt = tpl.format(x=payload[:9000], lang=target_lang)
    ok, txt = ai_chat(prompt)
    if not ok:
        raw_send(m.chat.id, R(T['ai_fail'], err=esc(txt)))
        return
    body = esc(txt)
    for part in chunk_text(body):
        raw_send(m.chat.id, R(T['ai_result'], body=part))
    if mode in ('gen', 'fix', 'convert'):
        code = extract_code(txt)
        fname = guess_filename(txt)
        folder = user_folder(uid)
        with open(os.path.join(folder, fname), 'w', encoding='utf-8') as f:
            f.write(code)
        ftype = 'js' if fname.endswith('.js') else 'py'
        add_file(uid, fname, ftype, len(code), 'approved')
        raw_send(m.chat.id, R(T['ai_saved'], name=esc(fname), uid=uid))
        send_file_doc(m.chat.id, os.path.join(folder, fname),
                      f"{pe('file')} <code>{esc(fname)}</code>")


# ══════════════════════════════════════════════════════════════════
#  BUTTON ROUTER
# ══════════════════════════════════════════════════════════════════
BTN = {
    sc('Upload Bot'): 'upload',
    sc('My Files'): 'files',
    sc('AI Studio'): 'ai',
    sc('API Hub'): 'api',
    sc('GitHub'): 'github',
    sc('Statistics'): 'stats',
    sc('Speed Test'): 'speed',
    sc('Auto Restart'): 'restart',
    sc('Restart'): 'restart',
    sc('Auto Review'): 'review',
    sc('Env Vars'): 'env',
    sc('Requirements'): 'req',
    sc('Resources'): 'res',
    sc('Live Logs'): 'logs',
    sc('Monitor'): 'monitor',
    sc('Deploy'): 'deploy',
    sc('Backup'): 'backup',
    sc('Editor'): 'edit',
    sc('Crashes'): 'crashes',
    sc('Plans'): 'plan',
    sc('Referral'): 'ref',
    sc('Help'): 'help',
    sc('Owner Console'): 'admin',
    sc('Broadcast'): 'broadcast',
    sc('Lock Bot'): 'lock',
    sc('Run All'): 'runall',
    sc('Contact Owner'): 'support',
}

# Plain-text aliases so a user can just type the feature name (normal or
# small-caps) instead of hunting for a command.
ALIAS = {
    'upload': 'upload', 'upload bot': 'upload', 'new bot': 'upload',
    'my files': 'files', 'files': 'files', 'my bots': 'files',
    'env': 'env', 'env vars': 'env', 'env var': 'env', 'environment': 'env',
    'variables': 'env', 'secrets': 'env',
    'req': 'req', 'requirements': 'req', 'dependencies': 'req', 'packages': 'req',
    'res': 'res', 'resources': 'res', 'usage': 'res', 'cpu': 'res', 'ram': 'res',
    'logs': 'logs', 'live logs': 'logs', 'log': 'logs',
    'restart': 'restart', 'reboot': 'restart', 'auto restart': 'restart',
    'monitor': 'monitor', 'monitoring': 'monitor', 'watch': 'monitor',
    'deploy': 'deploy', 'deployment': 'deploy', 'install': 'deploy',
    'backup': 'backup', 'export': 'backup', 'download': 'backup',
    'editor': 'edit', 'edit': 'edit', 'code editor': 'edit',
    'crashes': 'crashes', 'crash': 'crashes', 'errors': 'crashes',
    'plans': 'plan', 'plan': 'plan', 'pricing': 'plan', 'premium': 'plan',
    'referral': 'ref', 'refer': 'ref', 'invite': 'ref',
    'web': 'web', 'panel': 'web', 'url': 'web', 'site': 'web',
    'website': 'web', 'link': 'web', 'cloud panel': 'web',
    'ai': 'ai', 'ai studio': 'ai', 'generate': 'ai', 'code': 'ai',
    'github': 'github', 'repo': 'github', 'repository': 'github',
    'stats': 'stats', 'statistics': 'stats', 'status': 'stats',
    'speed': 'speed', 'speed test': 'speed', 'ping': 'speed',
    'help': 'help', 'menu': 'help', 'commands': 'help',
    'hi': 'help', 'hello': 'help', 'hey': 'help', 'start': 'help',
    'my bot': 'files', 'my bots': 'files', 'run my bot': 'files',
    'run my bots': 'files', 'list': 'files', 'show files': 'files',
    'owner': 'support', 'contact': 'support', 'contact owner': 'support',
    'support': 'support', 'admin': 'admin', 'console': 'admin',
    'owner console': 'admin', 'broadcast': 'broadcast', 'lock': 'lock',
    'lock bot': 'lock', 'run all': 'runall', 'runall': 'runall',
}


_DESC = {}
for _a, _b in _SC_MAP.items():
    _DESC.setdefault(_b, _a)


def _desmall(s):
    """Turn small-caps text back into plain ascii for matching."""
    return ''.join(_DESC.get(c, c) for c in s)


def route_action(chat_id, uid, act):
    """Single dispatcher shared by buttons, aliases and commands."""
    if act == 'upload':
        raw_send(chat_id, T['upload_prompt'], reply_keyboard=get_main_kb(uid), uid=uid)
    elif act == 'files':
        send_files(chat_id, uid)
    elif act == 'ai':
        send_ai_home(chat_id, uid)
    elif act == 'api':
        send_api_home(chat_id, uid)
    elif act == 'github':
        send_github_home(chat_id, uid)
    elif act == 'stats':
        send_stats(chat_id, uid)
    elif act == 'speed':
        send_speed(chat_id, uid)
    elif act == 'restart':
        hx_send_restart_home(chat_id, uid)
    elif act == 'review':
        send_review_home(chat_id, uid)
    elif act == 'env':
        hx_send_env_home(chat_id, uid)
    elif act == 'req':
        hx_send_req_home(chat_id, uid)
    elif act == 'res':
        hx_send_res_home(chat_id, uid)
    elif act == 'logs':
        hx_send_logs_home(chat_id, uid)
    elif act == 'monitor':
        hx_send_monitor_home(chat_id, uid)
    elif act == 'deploy':
        hx_send_deploy_home(chat_id, uid)
    elif act == 'backup':
        hx_backup(chat_id, uid)
    elif act == 'edit':
        hx_send_edit_home(chat_id, uid)
    elif act == 'crashes':
        hx_send_crash_home(chat_id, uid)
    elif act == 'plan':
        hx_send_plan(chat_id, uid)
    elif act == 'ref':
        hx_send_ref(chat_id, uid)
    elif act == 'web':
        _u = cf_url() or cf_start()
        if _u:
            raw_send(chat_id,
                     f"{pe('server')} <b>{sc('cloud host panel')}</b>\n"
                     f"{pe('info')} <b>{sc('live url')}</b>\n<code>{esc(_u)}</code>\n"
                     f"{pe('monitor')} <b>{sc('health')}</b>\n<code>{esc(_u)}/health</code>\n"
                     f"{pe('sparkle')} <i>{sc('powered by cloudflare tunnel · always on')}</i>")
        else:
            raw_send(chat_id, f"{pe('warn')} <b>{sc('tunnel starting, try again shortly')}</b>")
    elif act == 'help':
        raw_send(chat_id, T['help'], reply_keyboard=get_main_kb(uid), uid=uid)
    elif act == 'admin':
        send_admin_panel(chat_id, uid)
    elif act == 'broadcast':
        STATE[uid] = {'mode': 'broadcast'}
        raw_send(chat_id, f"{pe('megaphone')} {sc('send the broadcast text now')}")
    elif act == 'lock':
        save_setting('locked', not SETTINGS.get('locked'))
        state = sc('locked') if SETTINGS.get('locked') else sc('open')
        raw_send(chat_id, f"{pe('lock')} <b>{sc('bot is now')} {state}</b>",
                 reply_keyboard=get_main_kb(uid), uid=uid)
    elif act == 'runall':
        run_all_by(chat_id, uid)
    elif act == 'support':
        raw_send(chat_id,
                 f"{pe('support')} <b>{sc('contact owner')}</b>\n"
                 f"{pe('user')} {SUPPORT_USERNAME}\n"
                 f"{pe('info')} <i>{sc('reply time is usually under an hour.')}</i>")
    else:
        return False
    return True


def run_all_by(chat_id, uid):
    files = user_files(uid)
    if not files:
        raw_send(chat_id, T['files_empty'], reply_keyboard=get_main_kb(uid), uid=uid)
        return
    ok = 0
    for fname, meta in files.items():
        if not is_running(uid, fname):
            try:
                good, _ = launch(uid, fname, meta.get('ftype', 'py'), chat_id,
                                 notify=False)
                if good:
                    ok += 1
            except Exception:
                pass
    raw_send(chat_id, f"{pe('play')} <b>{sc('run all complete')}</b>\n"
                      f"{pe('ok')} {sc('started')}: <b>{ok}</b> / {len(files)}",
             reply_keyboard=get_main_kb(uid), uid=uid)


@bot.message_handler(content_types=['document'])
def on_doc(m):
    if SETTINGS.get('locked') and not is_owner(m.from_user.id):
        raw_send(m.chat.id, T['locked'])
        return
    register_user(m.from_user.id, m.from_user.first_name, m.from_user.username)
    handle_doc(m)


@bot.message_handler(content_types=['text'])
def on_text(m):
    uid = m.from_user.id
    text = (m.text or '').strip()
    register_user(uid, m.from_user.first_name, m.from_user.username)

    if SETTINGS.get('locked') and not is_owner(uid):
        raw_send(m.chat.id, T['locked'])
        return

    low = text.lower()

    # ---- hosting core router
    if handle_hosting_text(m, low, text):
        return

    # ---- reply-to-file AI shortcuts
    if m.reply_to_message and m.reply_to_message.document:
        doc = m.reply_to_message.document
        fname = doc.file_name or ''
        if low.split(' ')[0] in ('/fix', '/review', '/explain', '/convert', 'fix', 'review', 'explain'):
            mode = low.split(' ')[0].lstrip('/')
            path = os.path.join(user_folder(uid), fname)
            if not os.path.exists(path):
                raw_send(m.chat.id, f"{pe('no')} {sc('file not found locally, re-upload it')}")
                return
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                code = f.read()
            lang = text.partition(' ')[2].strip() or 'node'
            run_ai(m, mode, code, lang)
            return

    # ---- state machine
    st = STATE.get(uid)
    if st:
        mode = st.get('mode')
        if mode == 'github':
            STATE.pop(uid, None)
            ok, txt = github_lookup(text)
            raw_send(m.chat.id, txt, reply_keyboard=get_main_kb(uid), uid=uid)
            if ok:
                readme = github_fetch_readme(text)
                if readme:
                    ok2, summary = ai_chat(
                        "Summarise this repository README for a developer in max 8 short lines:\n\n"
                        + readme)
                    if ok2:
                        raw_send(m.chat.id, R(T['ai_result'], body=esc(summary)))
            return
        if mode in ('gen', 'fix', 'review', 'explain', 'convert'):
            STATE.pop(uid, None)
            run_ai(m, mode, text, st.get('lang', 'node'))
            return

    # ---- admin text commands
    if is_admin(uid):
        handled = handle_admin_text(m, low, text)
        if handled:
            return

    # ---- file commands: run / stop / delete / logs <name>
    for verb in ('run ', 'stop ', 'delete ', 'logs '):
        if low.startswith(verb):
            handle_file_cmd(m, verb.strip(), text[len(verb):].strip())
            return

    # ---- broadcast state (must run before anything that could swallow text)
    if STATE.get(uid, {}).get('mode') == 'broadcast':
        STATE.pop(uid, None)
        do_broadcast(m.chat.id, text)
        return

    # ---- keyboard buttons (exact label, small-caps or plain)
    if text in BTN:
        route_action(m.chat.id, uid, BTN[text])
        return

    # ---- natural-language / alias routing
    norm = _desmall(text).strip().lower()
    norm = re.sub(r'^[/!.]\s*', '', norm)
    norm = re.sub(r'[^\w\s]', ' ', norm)
    norm = re.sub(r'\s+', ' ', norm).strip()
    if norm in ALIAS:
        route_action(m.chat.id, uid, ALIAS[norm])
        return
    # first word alias (e.g. "env FOO=bar", "logs bot.py", "run bot.py")
    head = norm.split(' ')[0] if norm else ''
    if head in ALIAS and len(norm.split(' ')) == 1:
        route_action(m.chat.id, uid, ALIAS[head])
        return

    # ---- a bare filename that the user owns -> file actions
    for f in user_files(uid):
        if text.strip() == f or norm == f.lower():
            meta = user_files(uid)[f]
            run = is_running(uid, f)
            status = T['running'] if run else T['stopped']
            size = f"{round((meta.get('size') or 0) / 1024, 1)} KB"
            raw_send(m.chat.id,
                     R(T['file_row'], n=1, name=esc(f), status=status,
                       size=size, pid=meta.get('pid') or 0),
                     inline_keyboard=inline_file_kb(uid, f),
                     reply_keyboard=get_main_kb(uid), uid=uid)
            return

    # ---- last resort: helpful menu, never a dead-end error
    raw_send(m.chat.id, T['menu'], reply_keyboard=get_main_kb(uid), uid=uid,
             inline_keyboard=inline_menu_kb(uid))


def handle_file_cmd(m, verb, fname):
    uid = m.from_user.id
    files = user_files(uid)
    if fname not in files:
        raw_send(m.chat.id, f"{pe('no')} <b>{sc('file not found')}</b>\n"
                            f"{pe('file')} <code>{esc(fname)}</code>")
        return
    meta = files[fname]
    if verb == 'run':
        ok, info = launch(uid, fname, meta.get('ftype', 'py'), m.chat.id)
        if ok:
            raw_send(m.chat.id, f"{pe('play')} <b>{sc('started')}</b>\n"
                                f"{pe('file')} <code>{esc(fname)}</code>\n"
                                f"{pe('dot')} {sc('pid')}: <code>{info}</code>")
        else:
            raw_send(m.chat.id, R(T['error'], err=esc(info)))
    elif verb == 'stop':
        ok = stop_bot(uid, fname)
        raw_send(m.chat.id, f"{pe('stop')} <b>{sc('stopped')}</b>\n"
                            f"{pe('file')} <code>{esc(fname)}</code>"
                 if ok else f"{pe('info')} {sc('it was not running')}")
    elif verb == 'delete':
        if is_running(uid, fname):
            stop_bot(uid, fname)
        try:
            os.remove(os.path.join(user_folder(uid), fname))
        except Exception:
            pass
        delete_file_db(uid, fname)
        raw_send(m.chat.id, f"{pe('trash')} <b>{sc('deleted')}</b>\n"
                            f"{pe('file')} <code>{esc(fname)}</code>")
    elif verb == 'logs':
        body = tail_log(uid, fname)
        if not body.strip():
            raw_send(m.chat.id, T['logs_empty'])
        else:
            raw_send(m.chat.id, R(T['logs_head'], name=esc(fname),
                                  body=esc(body[-3400:])))


def handle_admin_text(m, low, text):
    uid = m.from_user.id
    parts = text.split()
    cmd = parts[0].lower().lstrip('/')
    try:
        if cmd == 'broadcast':
            body = text.partition(' ')[2].strip()
            if not body:
                STATE[uid] = {'mode': 'broadcast'}
                raw_send(m.chat.id, f"{pe('megaphone')} {sc('send the broadcast text now')}")
            else:
                do_broadcast(m.chat.id, body)
            return True
        if cmd == 'addadmin' and len(parts) > 1:
            add_admin(int(parts[1]))
            raw_send(m.chat.id, f"{pe('ok')} {sc('admin added')}: <code>{parts[1]}</code>")
            return True
        if cmd == 'removeadmin' and len(parts) > 1:
            del_admin(int(parts[1]))
            raw_send(m.chat.id, f"{pe('no')} {sc('admin removed')}: <code>{parts[1]}</code>")
            return True
        if cmd == 'addsub' and len(parts) > 2:
            add_sub(int(parts[1]), int(parts[2]))
            raw_send(m.chat.id, f"{pe('crown')} {sc('premium granted')}: <code>{parts[1]}</code> "
                                f"({parts[2]}d)")
            return True
        if cmd == 'removesub' and len(parts) > 1:
            del_sub(int(parts[1]))
            raw_send(m.chat.id, f"{pe('no')} {sc('premium removed')}")
            return True
        if cmd == 'checksub' and len(parts) > 1:
            t = int(parts[1])
            raw_send(m.chat.id, f"{pe('crown')} <code>{t}</code>: "
                                f"{sc('premium') if is_subscribed(t) else sc('free')}")
            return True
        if cmd == 'lock':
            save_setting('locked', True)
            raw_send(m.chat.id, f"{pe('lock')} <b>{sc('bot locked')}</b>")
            return True
        if cmd == 'unlock':
            save_setting('locked', False)
            raw_send(m.chat.id, f"{pe('ok')} <b>{sc('bot unlocked')}</b>")
            return True
        if cmd == 'runall':
            run_all(m)
            return True
        if cmd == 'approve':
            process_approval('a', int(parts[1]) if len(parts) > 1 else 0, uid, m.chat.id)
            return True
    except Exception as e:
        raw_send(m.chat.id, R(T['error'], err=esc(str(e)[:150])))
        return True
    return False


# ══════════════════════════════════════════════════════════════════
#  BROADCAST / RUN ALL
# ══════════════════════════════════════════════════════════════════
def do_broadcast(chat_id, body):
    t0 = time.time()
    targets = list(USER_DATA.keys())
    raw_send(chat_id, R(T['broadcast_start'], total=len(targets)))
    sent = failed = 0
    for u in targets:
        r = raw_send(u, f"{pe('megaphone')} <b>{sc('announcement')}</b>\n"
                        f"<b>{DIV}</b>\n{esc(body)}")
        if r.get('ok'):
            sent += 1
        else:
            failed += 1
        time.sleep(0.05)
    raw_send(chat_id, R(T['broadcast_done'], sent=sent, failed=failed,
                        secs=round(time.time() - t0, 1)))


def run_all(m):
    uid = m.from_user.id
    if not is_admin(uid):
        raw_send(m.chat.id, T['not_admin'])
        return
    started = 0
    for u, files in FILE_DATA.items():
        for fname, meta in files.items():
            if meta.get('status') == 'approved' and not is_running(u, fname):
                ok, _ = launch(u, fname, meta.get('ftype', 'py'), u, notify=False)
                if ok:
                    started += 1
    raw_send(m.chat.id, f"{pe('play')} <b>{sc('run all complete')}</b>\n"
                        f"{pe('dot')} {sc('started')}: <b>{started}</b>\n"
                        f"{pe('dot')} {sc('total running')}: <b>{len(PROCS)}</b>")


# ══════════════════════════════════════════════════════════════════
#  CALLBACK ROUTER
# ══════════════════════════════════════════════════════════════════
@bot.callback_query_handler(func=lambda c: True)
def on_cb(c):
    uid = c.from_user.id
    data = c.data or ''
    try:
        if handle_hosting_cb(c, data):
            return
        # every other callback edits the originating message too
        if c.message:
            EDIT_CTX[c.message.chat.id] = c.message.message_id
        if data == 'noop':
            answer_cb(c.id)
            return
        if data == 'm:menu':
            answer_cb(c.id)
            raw_edit(c.message.chat.id, c.message.message_id, T['menu'], inline_menu_kb(uid))
            return
        if data == 'm:upload':
            answer_cb(c.id, sc('send a .py .js or .zip file'))
            raw_send(c.message.chat.id, T['upload_prompt'], reply_keyboard=get_main_kb(uid), uid=uid)
            return
        if data == 'm:files':
            answer_cb(c.id)
            send_files(c.message.chat.id, uid)
            return
        if data == 'm:ai':
            answer_cb(c.id)
            raw_edit(c.message.chat.id, c.message.message_id, T['ai_home'], inline_ai_kb())
            return
        if data == 'm:api':
            answer_cb(c.id)
            raw_edit(c.message.chat.id, c.message.message_id, T['api_home'], inline_api_kb())
            return
        if data == 'm:github':
            answer_cb(c.id)
            send_github_home(c.message.chat.id, uid)
            return
        if data == 'm:stats':
            answer_cb(c.id)
            send_stats(c.message.chat.id, uid)
            return
        if data == 'm:speed':
            answer_cb(c.id)
            send_speed(c.message.chat.id, uid)
            return
        if data == 'm:restart':
            answer_cb(c.id)
            send_restart_home(c.message.chat.id, uid)
            return
        if data == 'm:review':
            answer_cb(c.id)
            send_review_home(c.message.chat.id, uid)
            return
        if data == 'm:help':
            answer_cb(c.id)
            raw_edit(c.message.chat.id, c.message.message_id, T['help'], inline_menu_kb(uid))
            return
        if data == 'm:test':
            answer_cb(c.id)
            raw_send(c.message.chat.id, build_test_card(), reply_keyboard=get_main_kb(uid), uid=uid)
            return
        if data == 'm:id':
            answer_cb(c.id)
            try:
                me = requests.get(f"{API_URL}/getMe", timeout=15).json().get('result', {})
            except Exception:
                me = {}
            raw_send(c.message.chat.id,
                     R(T['id_card'], name=esc(c.from_user.first_name or '-'),
                       uid=uid,
                       uname=('@' + c.from_user.username) if c.from_user.username else '-',
                       rank=rank_of(uid),
                       botname=esc(me.get('username', '-'))),
                     reply_keyboard=get_main_kb(uid), uid=uid)
            return
        if data == 'm:support':
            answer_cb(c.id)
            raw_send(c.message.chat.id,
                     f"{pe('support')} <b>{sc('contact owner')}</b>\n"
                     f"{pe('user')} {SUPPORT_USERNAME}\n"
                     f"{pe('info')} <i>{sc('reply time is usually under an hour.')}</i>")
            return
        if data == 'm:admin':
            answer_cb(c.id)
            send_admin_panel(c.message.chat.id, uid)
            return
        if data == 'm:broadcast':
            if not is_admin(uid):
                answer_cb(c.id, sc('admins only'), show_alert=True)
                return
            answer_cb(c.id)
            STATE[uid] = {'mode': 'broadcast'}
            raw_send(c.message.chat.id, f"{pe('megaphone')} {sc('send the broadcast text now')}")
            return
        if data == 'm:lock':
            if not is_admin(uid):
                answer_cb(c.id, sc('admins only'), show_alert=True)
                return
            answer_cb(c.id)
            save_setting('locked', not SETTINGS.get('locked'))
            state = sc('locked') if SETTINGS.get('locked') else sc('open')
            raw_send(c.message.chat.id,
                     f"{pe('lock')} <b>{sc('bot is now')} {state}</b>",
                     reply_keyboard=get_main_kb(uid), uid=uid)
            return
        if data == 'm:runall':
            if not is_admin(uid):
                answer_cb(c.id, sc('admins only'), show_alert=True)
                return
            answer_cb(c.id)
            run_all_by(c.message.chat.id, uid)
            return
        if data.startswith('ai:'):
            mode = data.split(':', 1)[1]
            answer_cb(c.id, sc('send your input'))
            STATE[uid] = {'mode': mode}
            label = {'gen': sc('generate code'), 'fix': sc('fix code'),
                     'review': sc('review code'), 'explain': sc('explain code'),
                     'convert': sc('convert code')}.get(mode, sc('ai'))
            raw_send(c.message.chat.id, R(T['ai_ask'], mode=label, hint=AI_HINTS.get(mode, '')))
            return
        if data.startswith('api:'):
            kind = data.split(':', 1)[1]
            answer_cb(c.id, sc('fetching...'))
            ok, txt = api_call(kind)
            raw_send(c.message.chat.id, txt)
            return
        if data.startswith('set:'):
            key = data.split(':', 1)[1]
            if key == 'restart':
                save_setting('auto_restart', not SETTINGS.get('auto_restart'))
                answer_cb(c.id, sc('auto restart') + ': ' +
                          (sc('on') if SETTINGS.get('auto_restart') else sc('off')))
                send_restart_home(c.message.chat.id, uid)
            elif key == 'review':
                save_setting('auto_review', not SETTINGS.get('auto_review'))
                answer_cb(c.id, sc('auto review') + ': ' +
                          (sc('on') if SETTINGS.get('auto_review') else sc('off')))
                send_review_home(c.message.chat.id, uid)
            return
        if data.startswith('ap:'):
            _, action, aid = data.split(':')
            if not is_admin(uid):
                answer_cb(c.id, sc('owner only'), True)
                return
            process_approval(action, int(aid), uid, c.message.chat.id)
            answer_cb(c.id, sc('done'))
            return
        if data.startswith('f:'):
            _, act, owner, fname = data.split(':', 3)
            owner = int(owner)
            if uid != owner and not is_admin(uid):
                answer_cb(c.id, sc('not your file'), True)
                return
            answer_cb(c.id, sc('working...'))
            if act == 'run':
                meta = user_files(owner).get(fname, {})
                ok, info = launch(owner, fname, meta.get('ftype', 'py'), c.message.chat.id)
                raw_send(c.message.chat.id,
                         f"{pe('play')} <b>{sc('started')}</b> — <code>{esc(fname)}</code>"
                         if ok else R(T['error'], err=esc(info)))
            elif act == 'stop':
                stop_bot(owner, fname)
                raw_send(c.message.chat.id,
                         f"{pe('stop')} <b>{sc('stopped')}</b> — <code>{esc(fname)}</code>")
            elif act == 'logs':
                body = tail_log(owner, fname)
                raw_send(c.message.chat.id,
                         R(T['logs_head'], name=esc(fname), body=esc(body[-3400:]))
                         if body.strip() else T['logs_empty'])
            elif act == 'del':
                if is_running(owner, fname):
                    stop_bot(owner, fname)
                try:
                    os.remove(os.path.join(user_folder(owner), fname))
                except Exception:
                    pass
                delete_file_db(owner, fname)
                raw_send(c.message.chat.id,
                         f"{pe('trash')} <b>{sc('deleted')}</b> — <code>{esc(fname)}</code>")
            elif act == 'rev':
                path = os.path.join(user_folder(owner), fname)
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8', errors='replace') as f:
                        code = f.read()
                    ok, txt = ai_review_code(code, fname)
                    raw_send(c.message.chat.id,
                             R(T['review_card'], name=esc(fname), body=esc(txt))
                             if ok else R(T['ai_fail'], err=esc(txt)))
            return
    except Exception as e:
        logger.error(f"callback {data}: {e}")
        answer_cb(c.id, sc('error'), True)
    finally:
        try:
            EDIT_CTX.pop(c.message.chat.id, None)
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════
#  BOT PROFILE SETUP
# ══════════════════════════════════════════════════════════════════
def setup_profile():
    name = f"{BOT_BRAND} ⚡ CLOUD HOST"
    desc = (sc("premium python & node hosting with env vars, live logs, resources, "
               "github deploy, backup, crash reports, ai studio and auto restart."))
    short = sc("premium cloud host · ai studio · api hub")
    cmds = [
        {"command": "start", "description": sc("open the main panel")},
        {"command": "upload", "description": sc("deploy a py js or zip bot")},
        {"command": "files", "description": sc("manage your running bots")},
        {"command": "env", "description": sc("per bot environment variables")},
        {"command": "req", "description": sc("install dependencies")},
        {"command": "res", "description": sc("cpu and ram per bot")},
        {"command": "logs", "description": sc("live log tail")},
        {"command": "restart", "description": sc("restart one or all bots")},
        {"command": "monitor", "description": sc("uptime watchdog")},
        {"command": "deploy", "description": sc("deploy from github")},
        {"command": "backup", "description": sc("download all your files")},
        {"command": "edit", "description": sc("patch a file in place")},
        {"command": "crashes", "description": sc("crash reports")},
        {"command": "plan", "description": sc("limits and premium plans")},
        {"command": "ref", "description": sc("your referral link")},
        {"command": "web", "description": sc("public cloud panel url")},
        {"command": "ai", "description": sc("ai code studio")},
        {"command": "github", "description": sc("import a public repo")},
        {"command": "stats", "description": sc("usage and server load")},
        {"command": "speed", "description": sc("latency benchmark")},
        {"command": "test", "description": sc("premium test card")},
        {"command": "help", "description": sc("full command guide")},
    ]
    calls = [
        ('setMyName', {'name': name}),
        ('setMyDescription', {'description': desc}),
        ('setMyShortDescription', {'short_description': short}),
        ('setMyCommands', {'commands': json.dumps(cmds)}),
    ]
    for ep, payload in calls:
        try:
            r = requests.post(f"{API_URL}/{ep}", data=payload, timeout=30).json()
            logger.info(f"{ep}: {r.get('ok')} {r.get('description', '')}")
        except Exception as e:
            logger.error(f"{ep}: {e}")
    logo = LOGO_512 if os.path.exists(LOGO_512) else LOGO_PATH
    if os.path.exists(logo):
        try:
            out = subprocess.run(
                ['curl', '-s', '-X', 'POST', f"{API_URL}/setMyProfilePhoto",
                 '-F', 'photo={"type":"static","photo":"attach://logo_file"}',
                 '-F', f'logo_file=@{logo};type=image/png'],
                capture_output=True, text=True, timeout=120).stdout
            r = json.loads(out) if out.strip().startswith('{') else {}
            logger.info(f"setMyProfilePhoto: {r.get('ok')} {r.get('description', '')}")
        except Exception as e:
            logger.error(f"setMyProfilePhoto: {e}")


# ══════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════════════════
#  HOSTING CORE v5 — env vars, requirements, resources, live logs, restart,
#  monitor, github deploy, backup, in-place editor, crash reports, plans,
#  referrals and an owner-only terminal.  Every string below is premium.
# ══════════════════════════════════════════════════════════════════════════════

def hx_init():
    with db() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS envs(
            uid INTEGER, fname TEXT, key TEXT, val TEXT,
            PRIMARY KEY(uid, fname, key))""")
        c.execute("""CREATE TABLE IF NOT EXISTS monitors(
            uid INTEGER, fname TEXT, PRIMARY KEY(uid, fname))""")
        c.execute("""CREATE TABLE IF NOT EXISTS refs(
            uid INTEGER PRIMARY KEY, by INTEGER, ts TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS crashes(
            uid INTEGER, fname TEXT, code INTEGER, err TEXT, ts TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS edits(
            uid INTEGER, fname TEXT, n INTEGER, ts TEXT)""")
    logger.info("hosting tables ready")


def hx_env(uid, fname):
    out = {}
    try:
        with db() as c:
            for r in c.execute("SELECT key, val FROM envs WHERE uid=? AND fname=?",
                               (uid, fname)):
                out[r['key']] = r['val']
    except Exception:
        pass
    return out


def hx_env_set(uid, fname, key, val):
    with db() as c:
        c.execute("INSERT OR REPLACE INTO envs(uid, fname, key, val) VALUES(?,?,?,?)",
                  (uid, fname, key, val))


def hx_env_del(uid, fname, key):
    with db() as c:
        c.execute("DELETE FROM envs WHERE uid=? AND fname=? AND key=?",
                  (uid, fname, key))


def hx_path(uid, fname):
    return os.path.join(user_folder(uid), fname)


def hx_exists(uid, fname):
    return fname in user_files(uid) and os.path.exists(hx_path(uid, fname))


def hx_human(n):
    try:
        n = float(n)
    except Exception:
        return '0 B'
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024.0
    return f"{n:.1f} TB"


def hx_uptime(sec):
    sec = int(max(0, sec))
    d, sec = divmod(sec, 86400)
    h, sec = divmod(sec, 3600)
    m, s = divmod(sec, 60)
    if d:
        return f"{d}d {h}h"
    if h:
        return f"{h}h {m}m"
    if m:
        return f"{m}m {s}s"
    return f"{s}s"


def hx_proc(uid, fname):
    with PROC_LOCK:
        info = PROCS.get((uid, fname))
    if not info:
        return None, None
    p = info.get('proc')
    if not p or p.poll() is not None:
        return None, info
    return p, info


def hx_file_list(uid):
    return sorted(user_files(uid).keys())


# ── requirements / dependency installer ──────────────────────────────────────
def hx_install(uid, fname, chat_id=None):
    folder = user_folder(uid)
    req = os.path.join(folder, 'requirements.txt')
    pkg = os.path.join(folder, 'package.json')
    pipf = os.path.join(folder, 'Pipfile')
    log = []
    ok = True
    try:
        if os.path.exists(req):
            log.append("$ pip install -r requirements.txt")
            r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '-r', req],
                               cwd=folder, capture_output=True, text=True, timeout=600)
            log.append((r.stdout or '')[-1200:] + (r.stderr or '')[-1200:])
            ok = ok and r.returncode == 0
        if os.path.exists(pkg):
            log.append("$ npm install --omit=dev")
            r = subprocess.run(['npm', 'install', '--omit=dev', '--no-audit', '--no-fund'],
                               cwd=folder, capture_output=True, text=True, timeout=600)
            log.append((r.stdout or '')[-1200:] + (r.stderr or '')[-1200:])
            ok = ok and r.returncode == 0
        if os.path.exists(pipf) and not os.path.exists(req):
            log.append("$ pipenv install --deploy")
            r = subprocess.run(['pipenv', 'install', '--deploy'],
                               cwd=folder, capture_output=True, text=True, timeout=600)
            log.append((r.stdout or '')[-1200:] + (r.stderr or '')[-1200:])
            ok = ok and r.returncode == 0
        if not log:
            log.append(sc('no requirements.txt or package.json found in this folder'))
    except Exception as e:
        ok = False
        log.append(str(e))
    body = '\n'.join(x for x in log if x).strip()[-2600:] or sc('done')
    return ok, body


# ── resource sampler ────────────────────────────────────────────────────────
def hx_res_row(uid, fname):
    p, info = hx_proc(uid, fname)
    if not p:
        return None
    try:
        import psutil
        pr = psutil.Process(p.pid)
        cpu = pr.cpu_percent(interval=0.25)
        ram = pr.memory_info().rss
        threads = pr.num_threads()
        up = time.time() - info.get('started', time.time())
        return {'name': fname, 'cpu': f"{cpu:.1f}", 'ram': hx_human(ram),
                'threads': threads, 'uptime': hx_uptime(up)}
    except Exception:
        return None


def hx_ports(uid, fname):
    p, _ = hx_proc(uid, fname)
    if not p:
        return []
    ports = []
    try:
        import psutil
        pr = psutil.Process(p.pid)
        procs = [pr] + pr.children(recursive=True)
        for x in procs:
            try:
                for c in x.net_connections(kind='inet'):
                    if c.status == 'LISTEN' and c.laddr:
                        ports.append(c.laddr.port)
            except Exception:
                pass
    except Exception:
        pass
    return sorted(set(ports))


# ── screens ─────────────────────────────────────────────────────────────────
def hx_files_or_hint(chat_id, uid):
    files = hx_file_list(uid)
    if not files:
        raw_send(chat_id, TX_FILES_EMPTY, reply_keyboard=get_main_kb(uid), uid=uid)
        return []
    return files


def hx_send_env_home(chat_id, uid, fname=None):
    files = hx_files_or_hint(chat_id, uid)
    if not files:
        return
    if not fname:
        lst = '\n'.join(f"{pe('dot')} <code>{esc(f)}</code>" for f in files[:25])
        raw_send(chat_id, R(TX_ENV_HOME, list=lst), reply_keyboard=get_main_kb(uid), uid=uid)
        return
    envs = hx_env(uid, fname)
    if envs:
        lst = '\n'.join(
            f"{pe('key2')} <code>{esc(k)}</code> = <code>{esc(v[:40])}</code>"
            for k, v in list(envs.items())[:30])
    else:
        lst = f"{pe('info')} {sc('no variables yet')}"
    raw_send(chat_id, R(TX_ENV_HOME, list=f"{pe('file')} <code>{esc(fname)}</code>\n{lst}\n\n"
                                         f"{pe('info')} {sc('set with')}: <code>/env {esc(fname)} KEY=value</code>"),
             reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_req_home(chat_id, uid, fname=None):
    files = hx_files_or_hint(chat_id, uid)
    if not files:
        return
    if not fname:
        lst = '\n'.join(f"{pe('dot')} <code>{esc(f)}</code>" for f in files[:25])
        raw_send(chat_id, R(TX_REQ_HOME, list=lst), reply_keyboard=get_main_kb(uid), uid=uid)
        return
    ok, body = hx_install(uid, fname, chat_id)
    head = f"{pe('ok')} {sc('dependencies installed')}" if ok else f"{pe('no')} {sc('install finished with errors')}"
    raw_send(chat_id, f"{head}\n<b>{DIV}</b>\n<pre>{esc(body[-2400:])}</pre>",
             reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_res_home(chat_id, uid):
    files = hx_files_or_hint(chat_id, uid)
    if not files:
        return
    rows = []
    for f in files:
        r = hx_res_row(uid, f)
        if r:
            rows.append(R(TX_RES_ROW, **r))
    body = '\n'.join(rows) if rows else f"{pe('info')} {sc('nothing is running right now')}"
    raw_send(chat_id, R(TX_RES_HOME, rows=body), reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_logs_home(chat_id, uid, fname=None):
    files = hx_files_or_hint(chat_id, uid)
    if not files:
        return
    if not fname:
        lst = '\n'.join(f"{pe('dot')} <code>{esc(f)}</code>" for f in files[:25])
        raw_send(chat_id, R(TX_LOGS_HOME, list=lst), reply_keyboard=get_main_kb(uid), uid=uid)
        return
    body = tail_log(uid, fname, 3200)
    if not body.strip():
        raw_send(chat_id, TX_LOGS_EMPTY, reply_keyboard=get_main_kb(uid), uid=uid)
        return
    raw_send(chat_id, R(TX_LOGS_HEAD, name=esc(fname), body=esc(body[-3000:])),
             inline_keyboard={'inline_keyboard': [[
                 ibtn(sc('Refresh'), f'hx:logs:{fname}', emoji_key='refresh', style='primary'),
                 ibtn(sc('Back'), 'm:menu', emoji_key='back', style='danger')]]},
             reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_restart_home(chat_id, uid):
    files = hx_files_or_hint(chat_id, uid)
    if not files:
        return
    lst = '\n'.join(
        f"{pe('dot')} <code>{esc(f)}</code> — "
        f"{(pe('ok') + ' ' + sc('running')) if is_running(uid, f) else (pe('no') + ' ' + sc('stopped'))}"
        for f in files[:25])
    raw_send(chat_id, R(TX_RESTART_HOME, auto=sc('on') if SETTINGS.get('auto_restart') else sc('off'),
                        count=SETTINGS.get('restart_count', 0),
                        last=SETTINGS.get('last_restart', '-'), list=lst),
             reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_monitor_home(chat_id, uid):
    files = hx_file_list(uid)
    if not files:
        raw_send(chat_id, TX_FILES_EMPTY, reply_keyboard=get_main_kb(uid), uid=uid)
        return
    rows, up, down = [], 0, 0
    for f in files:
        p, info = hx_proc(uid, f)
        if p:
            up += 1
            rows.append(f"{pe('ok')} <code>{esc(f)}</code> — {sc('up')} "
                        f"{hx_uptime(time.time() - info.get('started', time.time()))}")
        else:
            down += 1
            rows.append(f"{pe('no')} <code>{esc(f)}</code> — {sc('down')}")
    raw_send(chat_id, R(TX_MONITOR_HOME, rows='\n'.join(rows), up=up, down=down,
                        state=sc('on') if SETTINGS.get('monitor') else sc('off'),
                        alerts=SETTINGS.get('monitor_alerts', 0)),
             reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_deploy_home(chat_id, uid):
    raw_send(chat_id, TX_DEPLOY_HOME, reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_edit_home(chat_id, uid):
    files = hx_files_or_hint(chat_id, uid)
    if not files:
        return
    lst = '\n'.join(f"{pe('dot')} <code>{esc(f)}</code>" for f in files[:25])
    raw_send(chat_id, R(TX_EDIT_HOME, list=lst), reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_crash_home(chat_id, uid):
    rows = []
    try:
        with db() as c:
            for r in c.execute("SELECT fname, code, err, ts FROM crashes WHERE uid=? "
                               "ORDER BY ts DESC LIMIT 12", (uid,)):
                rows.append(R(TX_CRASH_ROW, name=esc(r['fname']), code=r['code'],
                              err=esc((r['err'] or '-')[:120]), when=esc(r['ts'])))
    except Exception:
        pass
    # also mine logs for tracebacks
    if not rows:
        for f in hx_file_list(uid):
            body = tail_log(uid, f, 4000)
            if 'Traceback' in body:
                last = [x for x in body.splitlines() if x.strip()][-1:]
                rows.append(R(TX_CRASH_ROW, name=esc(f), code='-',
                              err=esc((last[0] if last else 'traceback')[:120]),
                              when=sc('in logs')))
    body = '\n'.join(rows) if rows else f"{pe('ok')} {sc('no crashes recorded')}"
    raw_send(chat_id, R(TX_CRASH_HOME, rows=body), reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_plan(chat_id, uid):
    raw_send(chat_id, R(TX_PLAN, rank=rank_of(uid), limit=file_limit(uid),
                        exp=SUB_DATA.get(uid, '-')), reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_ref(chat_id, uid):
    try:
        with db() as c:
            n = c.execute("SELECT COUNT(*) AS n FROM refs WHERE by=?", (uid,)).fetchone()['n']
    except Exception:
        n = 0
    try:
        me = bot.get_me()
        uname = me.username
    except Exception:
        uname = 'qureshi_cloudbot'
    raw_send(chat_id, R(TX_REF, bot=uname, uid=uid, count=n), reply_keyboard=get_main_kb(uid), uid=uid)


def hx_send_term_home(chat_id, uid):
    if not is_owner(uid):
        raw_send(chat_id, TX_NOT_ADMIN)
        return
    raw_send(chat_id, TX_TERM_HOME, reply_keyboard=get_main_kb(uid), uid=uid)


# ── github deploy ───────────────────────────────────────────────────────────
def hx_deploy(chat_id, uid, repo):
    repo = repo.strip().replace('https://github.com/', '').replace('.git', '').strip('/')
    if repo.count('/') < 1:
        raw_send(chat_id, f"{pe('no')} {sc('send it as')} <code>owner/repo</code>")
        return
    raw_send(chat_id, f"{pe('loading')} {sc('cloning')} <code>{esc(repo)}</code> ...")
    folder = user_folder(uid)
    zpath = os.path.join(folder, f"_deploy_{uuid.uuid4().hex[:6]}.zip")
    ok = False
    for branch in ('main', 'master'):
        url = f"https://github.com/{repo}/archive/refs/heads/{branch}.zip"
        try:
            r = requests.get(url, timeout=90)
            if r.status_code == 200 and len(r.content) > 200:
                with open(zpath, 'wb') as f:
                    f.write(r.content)
                ok = True
                break
        except Exception:
            pass
    if not ok:
        raw_send(chat_id, f"{pe('no')} {sc('could not download that repository')}")
        return
    count = 0
    try:
        with zipfile.ZipFile(zpath) as z:
            names = [n for n in z.namelist() if not n.endswith('/')]
            for n in names:
                parts = n.split('/')[1:] if '/' in n else [n]
                if not parts:
                    continue
                rel = '/'.join(parts)
                if '..' in rel or rel.startswith('/'):
                    continue
                dest = os.path.join(folder, rel)
                if not os.path.abspath(dest).startswith(os.path.abspath(folder)):
                    continue
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with z.open(n) as src, open(dest, 'wb') as out:
                    out.write(src.read())
                count += 1
    except Exception as e:
        raw_send(chat_id, R(TX_ERROR, err=esc(str(e)[:200])))
        return
    finally:
        try:
            os.remove(zpath)
        except Exception:
            pass

    cand = ['bot.py', 'main.py', 'app.py', 'run.py', 'index.js', 'server.js', 'app.js']
    main_file = None
    for c in cand:
        if os.path.exists(os.path.join(folder, c)):
            main_file = c
            break
    if not main_file:
        for f in sorted(os.listdir(folder)):
            if f.endswith('.py'):
                main_file = f
                break
    if not main_file:
        for f in sorted(os.listdir(folder)):
            if f.endswith('.js'):
                main_file = f
                break
    if not main_file:
        raw_send(chat_id, f"{pe('warn')} {sc('downloaded')} {count} {sc('files but no entry point found')}")
        return
    ftype = 'js' if main_file.endswith('.js') else 'py'
    if main_file not in user_files(uid):
        add_file(uid, main_file, ftype, os.path.getsize(os.path.join(folder, main_file)), 'approved')
    okd, body = hx_install(uid, main_file, chat_id)
    deps = sc('installed') if okd else sc('skipped')
    raw_send(chat_id, R(TX_DEPLOY_OK, repo=esc(repo), files=count, main=esc(main_file), deps=deps))
    okr, info = launch(uid, main_file, ftype, chat_id, notify=True)
    if not okr:
        raw_send(chat_id, R(TX_ERROR, err=esc(str(info)[:200])))


# ── backup ──────────────────────────────────────────────────────────────────
def hx_backup(chat_id, uid):
    folder = user_folder(uid)
    files = [f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))]
    if not files:
        raw_send(chat_id, TX_FILES_EMPTY)
        return
    zpath = os.path.join(DATA_DIR, f"backup_{uid}_{int(time.time())}.zip")
    total = 0
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            p = os.path.join(folder, f)
            z.write(p, f)
            total += os.path.getsize(p)
    raw_send(chat_id, R(TX_BACKUP_OK, count=len(files), size=hx_human(total)))
    send_file_doc(chat_id, zpath, caption=f"{pe('backup')} <b>{sc('your backup')}</b>")
    try:
        os.remove(zpath)
    except Exception:
        pass


# ── editor ──────────────────────────────────────────────────────────────────
def hx_edit_view(chat_id, uid, fname):
    p = hx_path(uid, fname)
    if not os.path.exists(p):
        raw_send(chat_id, f"{pe('no')} {sc('file not found')}")
        return
    try:
        with open(p, 'r', encoding='utf-8', errors='replace') as f:
            body = f.read()
    except Exception as e:
        raw_send(chat_id, R(TX_ERROR, err=esc(str(e)[:150])))
        return
    lines = body.splitlines()
    shown = '\n'.join(f"{i+1:>3} │ {ln}" for i, ln in enumerate(lines[:120]))
    raw_send(chat_id, R(TX_EDIT_VIEW, name=esc(fname), body=esc(shown[-3000:])))


def hx_edit_write(chat_id, uid, fname, content):
    p = hx_path(uid, fname)
    if not os.path.exists(p):
        raw_send(chat_id, f"{pe('no')} {sc('file not found')}")
        return
    try:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(content)
        with db() as c:
            c.execute("INSERT INTO edits(uid, fname, n, ts) VALUES(?,?,?,?)",
                      (uid, fname, len(content.splitlines()), datetime.now().isoformat()))
    except Exception as e:
        raw_send(chat_id, R(TX_ERROR, err=esc(str(e)[:150])))
        return
    raw_send(chat_id, R(TX_EDIT_OK, name=esc(fname), n=len(content.splitlines())))


# ── terminal ────────────────────────────────────────────────────────────────
def hx_term(chat_id, uid, cmd):
    if not is_owner(uid):
        raw_send(chat_id, TX_NOT_ADMIN)
        return
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30,
                           cwd=BASE_DIR)
        out = (r.stdout or '') + (r.stderr or '')
        out = out.strip() or f"[exit {r.returncode}]"
    except Exception as e:
        out = str(e)
    raw_send(chat_id, R(TX_TERM_OUT, body=esc(out[-3200:])))


# ── restart ─────────────────────────────────────────────────────────────────
def hx_restart(chat_id, uid, target):
    if target in ('all', '*'):
        n = 0
        for f, meta in list(user_files(uid).items()):
            if is_running(uid, f):
                stop_bot(uid, f)
            ok, _ = launch(uid, f, meta.get('ftype', 'py'), chat_id, notify=False)
            n += 1 if ok else 0
        raw_send(chat_id, f"{pe('refresh')} <b>{sc('restarted')}</b> {n} {sc('bot(s)')}")
        return
    meta = user_files(uid).get(target)
    if not meta:
        raw_send(chat_id, f"{pe('no')} {sc('unknown file')} <code>{esc(target)}</code>")
        return
    stop_bot(uid, target)
    time.sleep(1)
    ok, info = launch(uid, target, meta.get('ftype', 'py'), chat_id, notify=True)
    if ok:
        raw_send(chat_id, f"{pe('refresh')} <b>{sc('restarted')}</b> <code>{esc(target)}</code> "
                          f"{pe('dot')} pid <code>{info}</code>")
    else:
        raw_send(chat_id, R(TX_ERROR, err=esc(str(info)[:200])))


# ── inline keyboard for hosting ─────────────────────────────────────────────
def hosting_kb():
    return {'inline_keyboard': [
        [ibtn(sc('Env Vars'), 'hx:env', emoji_key='env', style='primary'),
         ibtn(sc('Requirements'), 'hx:req', emoji_key='req', style='primary')],
        [ibtn(sc('Resources'), 'hx:res', emoji_key='res', style='primary'),
         ibtn(sc('Live Logs'), 'hx:logs', emoji_key='live', style='primary')],
        [ibtn(sc('Restart'), 'hx:restart', emoji_key='restart', style='primary'),
         ibtn(sc('Monitor'), 'hx:monitor', emoji_key='monitor', style='success')],
        [ibtn(sc('Deploy'), 'hx:deploy', emoji_key='deploy', style='success'),
         ibtn(sc('Backup'), 'hx:backup', emoji_key='backup', style='primary')],
        [ibtn(sc('Editor'), 'hx:edit', emoji_key='edit', style='primary'),
         ibtn(sc('Crashes'), 'hx:crashes', emoji_key='crash', style='danger')],
        [ibtn(sc('Plans'), 'hx:plan', emoji_key='plan', style='primary'),
         ibtn(sc('Referral'), 'hx:ref', emoji_key='ref', style='primary')],
        [ibtn(sc('Back'), 'm:menu', emoji_key='back', style='danger')],
    ]}


# ── text router ─────────────────────────────────────────────────────────────
HX_CMDS = ('/env', '/req', '/res', '/logs', '/restart', '/monitor', '/deploy',
           '/backup', '/edit', '/crashes', '/plan', '/ref', '/term', '/port',
           '/web', '/panel', '/url')


def handle_hosting_text(m, low, text):
    uid = m.from_user.id
    chat_id = m.chat.id
    parts = text.split(' ', 2)
    cmd = parts[0].lower().split('@')[0]
    arg = parts[1].strip() if len(parts) > 1 else ''
    rest = parts[2].strip() if len(parts) > 2 else ''

    if cmd == '/env':
        if not arg:
            hx_send_env_home(chat_id, uid)
            return True
        if '=' in arg:
            k, v = arg.split('=', 1)
            hx_env_set(uid, arg.split('=')[0].strip(), k.strip(), v.strip())
            raw_send(chat_id, R(TX_ENV_SET, name=esc(arg.split('=')[0].strip()),
                                key=esc(k.strip())))
            return True
        if arg.startswith('-'):
            hx_env_del(uid, arg[1:].strip(), '')
            raw_send(chat_id, f"{pe('trash')} {sc('variable removed')}")
            return True
        if len(parts) == 2 and arg in user_files(uid):
            hx_send_env_home(chat_id, uid, arg)
            return True
        # /env file KEY=value
        if rest and '=' in rest and arg in user_files(uid):
            k, v = rest.split('=', 1)
            hx_env_set(uid, arg, k.strip(), v.strip())
            raw_send(chat_id, R(TX_ENV_SET, name=esc(arg), key=esc(k.strip())))
            return True
        if arg in user_files(uid):
            hx_send_env_home(chat_id, uid, arg)
            return True
        raw_send(chat_id, f"{pe('info')} {sc('usage')}: <code>/env file.py KEY=value</code>")
        return True

    if cmd == '/req':
        hx_send_req_home(chat_id, uid, arg or None)
        return True

    if cmd == '/res':
        hx_send_res_home(chat_id, uid)
        return True

    if cmd == '/logs':
        hx_send_logs_home(chat_id, uid, arg or None)
        return True

    if cmd == '/restart':
        if not arg:
            hx_send_restart_home(chat_id, uid)
        else:
            hx_restart(chat_id, uid, arg)
        return True

    if cmd == '/monitor':
        SETTINGS['monitor'] = not SETTINGS.get('monitor')
        save_setting('monitor', SETTINGS['monitor'])
        hx_send_monitor_home(chat_id, uid)
        return True

    if cmd == '/deploy':
        if not arg:
            hx_send_deploy_home(chat_id, uid)
        else:
            hx_deploy(chat_id, uid, arg)
        return True

    if cmd == '/backup':
        hx_backup(chat_id, uid)
        return True

    if cmd in ('/web', '/panel', '/url'):
        u = cf_url() or cf_start()
        if not u:
            raw_send(chat_id, f"{pe('warn')} <b>{sc('tunnel is starting, try again in 10 seconds')}</b>")
            return True
        raw_send(chat_id,
                 f"{pe('server')} <b>{sc('cloud host panel')}</b>\n"
                 f"{pe('info')} <b>{sc('live url')}</b>\n"
                 f"<code>{esc(u)}</code>\n"
                 f"{pe('monitor')} <b>{sc('health')}</b>\n"
                 f"<code>{esc(u)}/health</code>\n"
                 f"{pe('sparkle')} <i>{sc('powered by cloudflare tunnel · always on')}</i>")
        return True

    if cmd == '/edit':
        if not arg:
            hx_send_edit_home(chat_id, uid)
            return True
        if '::' in text:
            fname = arg.split('::')[0].strip()
            content = text.split('::', 1)[1]
            hx_edit_write(chat_id, uid, fname, content)
            return True
        hx_edit_view(chat_id, uid, arg)
        return True

    if cmd == '/crashes':
        hx_send_crash_home(chat_id, uid)
        return True

    if cmd == '/plan':
        hx_send_plan(chat_id, uid)
        return True

    if cmd == '/ref':
        hx_send_ref(chat_id, uid)
        return True

    if cmd == '/term':
        if not arg:
            hx_send_term_home(chat_id, uid)
        else:
            hx_term(chat_id, uid, text.split(' ', 1)[1])
        return True

    if cmd == '/port':
        if not arg:
            raw_send(chat_id, f"{pe('info')} {sc('usage')}: <code>/port file.py</code>")
            return True
        ports = hx_ports(uid, arg)
        if ports:
            raw_send(chat_id, f"{pe('port')} <b>{sc('listening ports')}</b>\n" +
                     '\n'.join(f"{pe('dot')} <code>{p}</code>" for p in ports))
        else:
            raw_send(chat_id, f"{pe('info')} {sc('no listening ports detected')}")
        return True

    return False


# ── callback router ─────────────────────────────────────────────────────────
def handle_hosting_cb(c, data):
    uid = c.from_user.id
    chat_id = c.message.chat.id
    if not data.startswith('hx:'):
        return False
    action = data.split(':', 1)[1]
    answer_cb(c.id)
    EDIT_CTX[chat_id] = c.message.message_id
    if action == 'env':
        hx_send_env_home(chat_id, uid)
    elif action == 'req':
        hx_send_req_home(chat_id, uid)
    elif action == 'res':
        hx_send_res_home(chat_id, uid)
    elif action == 'logs':
        hx_send_logs_home(chat_id, uid)
    elif action.startswith('logs:'):
        hx_send_logs_home(chat_id, uid, action.split(':', 1)[1])
    elif action == 'restart':
        hx_send_restart_home(chat_id, uid)
    elif action == 'monitor':
        hx_send_monitor_home(chat_id, uid)
    elif action == 'deploy':
        hx_send_deploy_home(chat_id, uid)
    elif action == 'backup':
        hx_backup(chat_id, uid)
    elif action == 'edit':
        hx_send_edit_home(chat_id, uid)
    elif action == 'crashes':
        hx_send_crash_home(chat_id, uid)
    elif action == 'plan':
        hx_send_plan(chat_id, uid)
    elif action == 'ref':
        hx_send_ref(chat_id, uid)
    elif action == 'hosting':
        raw_edit(chat_id, c.message.message_id, TX_MENU, hosting_kb())
    elif action == 'term':
        hx_send_term_home(chat_id, uid)
    elif action == 'port':
        files = hx_file_list(uid)
        if not files:
            raw_send(chat_id, TX_FILES_EMPTY, reply_keyboard=get_main_kb(uid), uid=uid)
            return True
        lines = [f"{pe('server')} <b>{sc('listening ports')}</b>",
                 f"<b>{'━' * 18}</b>"]
        any_port = False
        for f in files:
            ps = hx_ports(uid, f)
            if ps:
                any_port = True
                lines.append(f"{pe('dot')} <code>{esc(f)}</code> → "
                             + ', '.join(f"<code>{p}</code>" for p in ps))
        if not any_port:
            lines.append(f"{pe('info')} <i>{sc('no open ports right now.')}</i>")
        raw_send(chat_id, '\n'.join(lines), reply_keyboard=get_main_kb(uid), uid=uid)
    elif action == 'web':
        _u = cf_url() or cf_start()
        if _u:
            raw_send(chat_id,
                     f"{pe('server')} <b>{sc('cloud host panel')}</b>\n"
                     f"{pe('info')} <b>{sc('live url')}</b>\n<code>{esc(_u)}</code>\n"
                     f"{pe('monitor')} <b>{sc('health')}</b>\n<code>{esc(_u)}/health</code>\n"
                     f"{pe('sparkle')} <i>{sc('powered by cloudflare tunnel · always on')}</i>")
        else:
            raw_send(chat_id, f"{pe('warn')} <b>{sc('tunnel starting, try again shortly')}</b>")
    EDIT_CTX.pop(chat_id, None)
    return True


# ── monitor loop: uptime watchdog + crash recording ─────────────────────────
def hx_monitor_loop():
    while True:
        time.sleep(45)
        try:
            if not SETTINGS.get('monitor'):
                continue
            for uid, files in list(FILE_DATA.items()):
                for fname, meta in list(files.items()):
                    if meta.get('status') != 'approved':
                        continue
                    p, info = hx_proc(uid, fname)
                    if p:
                        continue
                    lp = log_path(uid, fname)
                    code = 0
                    err = ''
                    if info and info.get('proc'):
                        code = info['proc'].returncode or 0
                    if os.path.exists(lp):
                        body = tail_log(uid, fname, 3000)
                        if 'Traceback' in body:
                            err = body.strip().splitlines()[-1][:200]
                    if code or err:
                        try:
                            with db() as c:
                                c.execute("INSERT INTO crashes(uid, fname, code, err, ts) "
                                          "VALUES(?,?,?,?,?)",
                                          (uid, fname, code, err, datetime.now().isoformat()))
                        except Exception:
                            pass
                        SETTINGS['monitor_alerts'] = int(SETTINGS.get('monitor_alerts', 0)) + 1
                        save_setting('monitor_alerts', SETTINGS['monitor_alerts'])
                        if meta.get('auto_restart', 1):
                            launch(uid, fname, meta.get('ftype', 'py'), uid, notify=False)
        except Exception as e:
            logger.error(f"monitor: {e}")


def cleanup():
    with PROC_LOCK:
        for (u, f), info in list(PROCS.items()):
            try:
                kill_tree(info['proc'])
            except Exception:
                pass


def main():
    init_db()
    load_data()
    hx_init()
    keep_alive()
    logger.info("=" * 52)
    logger.info(f"🤖 {BOT_TITLE}  v{BOT_VERSION}")
    logger.info(f"🔑 Owner: {OWNER_ID}")
    logger.info(f"🛡️ Admins: {sorted(ADMIN_IDS)}")
    logger.info(f"🎨 Premium emoji mapped: {len(PEM)}")
    logger.info("=" * 52)

    threading.Thread(target=setup_profile, daemon=True).start()
    threading.Thread(target=watchdog_loop, daemon=True).start()
    threading.Thread(target=heartbeat_loop, daemon=True).start()
    threading.Thread(target=hx_monitor_loop, daemon=True).start()

    # resume approved bots
    resumed = 0
    for u, files in FILE_DATA.items():
        for fname, meta in files.items():
            if meta.get('status') == 'approved':
                ok, _ = launch(u, fname, meta.get('ftype', 'py'), u, notify=False)
                if ok:
                    resumed += 1
    logger.info(f"resumed {resumed} approved bot(s)")

    send_test_dm('startup')
    logger.info("🚀 Polling started ...")
    while True:
        try:
            bot.infinity_polling(timeout=30, long_polling_timeout=25,
                                 allowed_updates=['message', 'callback_query'])
        except Exception as e:
            logger.error(f"polling crashed: {e}")
            time.sleep(5)


if __name__ == '__main__':
    atexit.register(cleanup)
    signal.signal(signal.SIGTERM, lambda *a: (cleanup(), sys.exit(0)))
    main()

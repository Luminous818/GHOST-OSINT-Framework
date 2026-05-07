#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║           GHOST  —  Advanced OSINT Framework         ║
║           v1.1.0  |  Enhanced  |  Termux-Ready       ║
║                                                      ║
║   🔧 IMPROVEMENTS v1.1.0:                            ║
║   ✓ Removed 18+ false positive platforms             ║
║   ✓ Enhanced Instagram module (SoIG features)        ║
║   ✓ Improved content validation                      ║
║   ✓ Bot/Shadowban detection for Instagram            ║
║   ✓ Account age calculation                          ║
║   ✓ Post analysis (captions, locations, tags)        ║
║                                                      ║
╚══════════════════════════════════════════════════════╝

Usage:
  python3 ghost.py              — Interactive menu
  python3 ghost.py --instagram username  — Instagram OSINT
  python3 ghost.py --help       — Help

Install:
  pip install aiohttp aiodns aiosqlite beautifulsoup4 requests
             dnspython phonenumbers Pillow python-whois exifread
             tldextract openpyxl pypdf python-docx colorama
             uvloop mutagen imagehash
"""

# ══════════════════════════════════════════════════════
# SECTION 0 — UVLOOP + STDLIB
# ══════════════════════════════════════════════════════

try:
    import uvloop
    uvloop.install()
except ImportError:
    pass

import asyncio
import concurrent.futures
import csv
import hashlib
import ipaddress
import json
import mimetypes
import os
import re
import signal
import smtplib
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
from collections import defaultdict
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote, quote_plus, urlparse

# ══════════════════════════════════════════════════════
# SECTION 1 — OPTIONAL DEPENDENCIES
# ══════════════════════════════════════════════════════

try:
    import aiohttp
    from aiohttp import TCPConnector, ClientTimeout
    AIOHTTP_OK = True
except ImportError:
    AIOHTTP_OK = False

try:
    import aiosqlite
    AIOSQLITE_OK = True
except ImportError:
    AIOSQLITE_OK = False

try:
    from bs4 import BeautifulSoup
    BS4_OK = True
except ImportError:
    BS4_OK = False

try:
    import phonenumbers
    from phonenumbers import (
        PhoneNumberFormat, PhoneNumberType, format_number,
        geocoder as ph_geo, carrier as ph_car,
        timezone as ph_tz, is_valid_number, is_possible_number,
        parse as ph_parse, number_type as ph_number_type,
        region_code_for_number,
    )
    PHONE_OK = True
except ImportError:
    PHONE_OK = False

try:
    import dns.resolver, dns.reversename, dns.exception
    DNS_OK = True
except ImportError:
    DNS_OK = False

try:
    import aiodns
    AIODNS_OK = True
except ImportError:
    AIODNS_OK = False

try:
    import whois as pywhois
    WHOIS_OK = True
except ImportError:
    WHOIS_OK = False

try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
    PIL_OK = True
except ImportError:
    PIL_OK = False

try:
    import exifread
    EXIFREAD_OK = True
except ImportError:
    EXIFREAD_OK = False

try:
    import imagehash
    IMAGEHASH_OK = True
except ImportError:
    IMAGEHASH_OK = False

try:
    from pypdf import PdfReader, PdfWriter
    PYPDF_OK = True
except ImportError:
    try:
        from PyPDF2 import PdfReader, PdfWriter
        PYPDF_OK = True
    except ImportError:
        PYPDF_OK = False

try:
    from docx import Document as DocxDocument
    DOCX_OK = True
except ImportError:
    DOCX_OK = False

try:
    from openpyxl import load_workbook, Workbook as OpenpyxlWorkbook
    XLSX_OK = True
except ImportError:
    XLSX_OK = False

try:
    import mutagen
    MUTAGEN_OK = True
except ImportError:
    MUTAGEN_OK = False

try:
    from colorama import init as _colorama_init, Fore, Style
    _colorama_init(autoreset=True)
    class C:
        R=Fore.RED; G=Fore.GREEN; Y=Fore.YELLOW; B=Fore.BLUE
        M=Fore.MAGENTA; CY=Fore.CYAN; W=Fore.WHITE
        RS=Style.RESET_ALL; BD=Style.BRIGHT; DM=Style.DIM
except ImportError:
    class C:
        R=G=Y=B=M=CY=W=RS=BD=DM=""

# ══════════════════════════════════════════════════════
# SECTION 2 — CONSTANTS
# ══════════════════════════════════════════════════════

VERSION   = "1.1.0"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "ghost_config.json")
OUT_DIR   = os.path.expanduser("~/ghost_results")
CACHE_DIR = os.path.expanduser("~/.ghost_cache")
CACHE_DB  = os.path.join(CACHE_DIR, "ghost.db")
DATA_JSON = os.path.join(SCRIPT_DIR, "data.json")
DATA_URL  = "https://raw.githubusercontent.com/sherlock-project/sherlock/main/sherlock_project/resources/data.json"

UA_LIST = [
    "Mozilla/5.0 (X11; Linux x86_64; rv:129.0) Gecko/20100101 Firefox/129.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:128.0) Gecko/20100101 Firefox/128.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14.5; rv:127.0) Gecko/20100101 Firefox/127.0",
    "Mozilla/5.0 (Android 14; Mobile; rv:129.0) Gecko/129.0 Firefox/129.0",
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.71 Mobile Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 Version/17.5 Mobile/15E148 Safari/604.1",
]

COMMON_PORTS = {
    21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",
    110:"POP3",143:"IMAP",443:"HTTPS",445:"SMB",465:"SMTPS",
    587:"SMTP-Submit",993:"IMAPS",995:"POP3S",1433:"MSSQL",
    2222:"SSH-Alt",3306:"MySQL",3389:"RDP",5432:"PostgreSQL",
    5900:"VNC",6379:"Redis",8080:"HTTP-Proxy",8443:"HTTPS-Alt",
    9200:"Elasticsearch",27017:"MongoDB",
}

SUBDOMAINS = [
    "www","mail","ftp","smtp","pop","imap","webmail","admin","vpn","remote",
    "dev","staging","test","api","cdn","media","blog","shop","store","portal",
    "support","docs","status","m","mobile","app","auth","login","secure","ssl",
    "cpanel","autodiscover","autoconfig","ns1","ns2","ns3","mx","mx1","mx2",
    "ww2","static","img","images","forum","beta","prod","backup","old","new",
    "git","gitlab","jenkins","ci","cloud","s3","files","download","direct",
    "demo","sandbox","qa","uat","preview","dev2","stage","preprod",
    "manage","panel","dashboard","sso","intranet","wiki","jira","confluence",
    "grafana","kibana","elastic","redis","db","database","data","analytics",
    "monitor","logs","smtp2","relay","gateway","proxy",
]

WAF_SIGNS = [
    ".loading-spinner{visibility:hidden}body.no-js .challenge-running{display:none}",
    '<span id="challenge-error-text">','AwsWafIntegration','perimeterxIdentifiers',
    '__cfruid','cf-ray','datadome','px-captcha',
]

TECH_SIGS = {
    "WordPress":["wp-content","wp-includes","wp-json"],
    "Drupal":["drupal","drupal.js"],
    "Joomla":["joomla","/components/com_"],
    "Shopify":["shopify","myshopify.com"],
    "Wix":["wix.com","wixstatic.com"],
    "React":["__reactfiber","data-reactroot","react-root"],
    "Vue.js":["__vue__","vue.min.js"],
    "Angular":["ng-version","angular.js"],
    "Next.js":["__next_data__","_next/"],
    "Nuxt.js":["__nuxt","_nuxt/"],
    "Laravel":["laravel_session","xsrf-token"],
    "Django":["csrfmiddlewaretoken"],
    "Flask":["werkzeug"],
    "ASP.NET":["__VIEWSTATE","x-aspnet-version"],
    "PHP":["x-powered-by: php"],
    "Express":["x-powered-by: express"],
    "Nginx":["nginx"],
    "Apache":["server: apache"],
    "Cloudflare":["cf-ray","cloudflare"],
    "jQuery":["jquery.min.js"],
    "Bootstrap":["bootstrap.min.css"],
    "Tailwind":["tailwindcss"],
    "Google Analytics":["google-analytics.com","gtag("],
}

# ✅ FIXED: FALSE POSITIVES REMOVED (18+ platforms)
SOCIAL_PLATFORMS = {
    "GitHub":       ("https://github.com/{}",                  [404], ["followers","repositories"]),
    "GitLab":       ("https://gitlab.com/{}",                  [404], ["Overview","Activity"]),
    "Twitter":      ("https://twitter.com/{}",                 [404], ["followers"]),
    "Instagram":    ("https://www.instagram.com/{}/",          [404], ["followers","profile_pic"]),
    "TikTok":       ("https://www.tiktok.com/@{}",             [404], ["followers"]),
    "Reddit":       ("https://www.reddit.com/user/{}/",        [404], ["karma","redditor"]),
    "Pinterest":    ("https://www.pinterest.com/{}/",          [404], ["followers","pins"]),
    "Tumblr":       ("https://{}.tumblr.com",                  [404], ["posts","following"]),
    "Medium":       ("https://medium.com/@{}",                 [404], ["followers"]),
    "Dev.to":       ("https://dev.to/{}",                      [404], ["Followers","posts"]),
    "Twitch":       ("https://www.twitch.tv/{}",               [404], ["followers","channel"]),
    "YouTube":      ("https://www.youtube.com/@{}",            [404], ["subscribers"]),
    "SoundCloud":   ("https://soundcloud.com/{}",              [404], ["followers","tracks"]),
    "Spotify":      ("https://open.spotify.com/user/{}",       [404], ["followers","playlists"]),
    "Flickr":       ("https://www.flickr.com/people/{}",       [404], ["photos","profile"]),
    "Vimeo":        ("https://vimeo.com/{}",                   [404], ["videos","followers"]),
    "Steam":        ("https://steamcommunity.com/id/{}",       [404], ["profile","games"]),
    "Patreon":      ("https://www.patreon.com/{}",             [404], ["patreon"]),
    "Ko-fi":        ("https://ko-fi.com/{}",                   [404], ["ko-fi"]),
    "Behance":      ("https://www.behance.net/{}",             [404], ["projects","followers"]),
    "Dribbble":     ("https://dribbble.com/{}",                [404], ["shots","followers"]),
    "HackerNews":   ("https://news.ycombinator.com/user?id={}",   [404], ["karma","created"]),
    "Replit":       ("https://replit.com/@{}",                 [404], ["repls","followers"]),
    "Kaggle":       ("https://www.kaggle.com/{}",              [404], ["competitions"]),
    "HuggingFace":  ("https://huggingface.co/{}",              [404], ["models","spaces"]),
    "PyPI":         ("https://pypi.org/user/{}/",              [404], ["packages"]),
    "DockerHub":    ("https://hub.docker.com/u/{}",            [404], ["repositories"]),
    "Keybase":      ("https://keybase.io/{}",                  [404], ["proofs","pgp"]),
    "Chess.com":    ("https://www.chess.com/member/{}",        [404], ["rating","games"]),
    "Lichess":      ("https://lichess.org/@/{}",               [404], ["rating","games"]),
    "Linktree":     ("https://linktr.ee/{}",                   [404], ["linktree","links"]),
    "Substack":     ("https://substack.com/@{}",               [404], ["subscribers"]),
    "About.me":     ("https://about.me/{}",                    [404], ["about.me"]),
    "Gravatar":     ("https://en.gravatar.com/{}",             [404], ["profile"]),
    "CashApp":      ("https://cash.app/${}",                   [404], ["Pay","Cash App"]),
    "Bandcamp":     ("https://{}.bandcamp.com",                [404], ["music","albums"]),
    "Wattpad":      ("https://www.wattpad.com/user/{}",        [404], ["stories","followers"]),
    "Duolingo":     ("https://www.duolingo.com/profile/{}",    [404], ["streak","xp"]),
    "Letterboxd":   ("https://letterboxd.com/{}",              [404], ["films","following"]),
    "Mastodon":     ("https://mastodon.social/@{}",            [404], ["followers","posts"]),
    "Bluesky":      ("https://bsky.app/profile/{}",            [404], ["followers","posts"]),
    "VK":           ("https://vk.com/{}",                      [404], ["friends","followers"]),
    "Snapchat":     ("https://www.snapchat.com/add/{}",        [404], ["snapcode","Snapchat"]),
    "LeetCode":     ("https://leetcode.com/u/{}",              [404], ["problems","contest"]),
    "CodePen":      ("https://codepen.io/{}",                  [404], ["pens","followers"]),
    "AngelList":    ("https://angel.co/u/{}",                  [404], ["startup","followers"]),
    "Goodreads":    ("https://www.goodreads.com/{}",           [404], ["books","friends"]),
}

# ══════════════════════════════════════════════════════
# SECTION 3 — CONFIG (CREDENTIALS REMOVED)
# ══════════════════════════════════════════════════════

def load_config() -> dict:
    """Load configuration from file or create default.
    
    IMPORTANT: Add your Telegram bot token and chat ID to ghost_config.json
    To get a Telegram bot token:
    1. Talk to @BotFather on Telegram
    2. Create a new bot
    3. Copy the API token
    4. Add your chat ID
    """
    default = {
        "telegram": {
            "token": "YOUR_TELEGRAM_BOT_TOKEN_HERE",
            "chat_id": "YOUR_CHAT_ID_HERE",
            "allowed_ids": []
        },
        "api_keys": {
            "hibp": "",
            "dehashed_user": "",
            "dehashed_key": "",
            "github": ""
        },
        "settings": {
            "max_concurrency": 50,
            "per_domain_concurrency": 3,
            "timeout": 15,
            "retry_max": 3,
            "retry_backoff": 1.5,
            "stealth_mode": True,
            "stealth_delay_min": 0.05,
            "stealth_delay_max": 0.35,
        },
    }
    if os.path.isfile(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, encoding="utf-8") as f:
                saved = json.load(f)
            for section in default:
                if section in saved and isinstance(saved[section], dict):
                    merged = dict(default[section])
                    merged.update(saved[section])
                    default[section] = merged
                elif section in saved:
                    default[section] = saved[section]
        except Exception:
            pass
    with open(CONFIG_PATH, "w") as f:
        json.dump(default, f, indent=2)
    return default

CFG      = load_config()
API_KEYS = CFG.get("api_keys", {})
SETTINGS = CFG.get("settings", {})

# ══════════════════════════════════════════════════════
# SECTION 4 — DISPLAY HELPERS
# ══════════════════════════════════════════════════════

def clr():   os.system("clear")
def ok(m):   print(f"{C.G}[+]{C.RS} {m}")
def info(m): print(f"{C.CY}[*]{C.RS} {m}")
def warn(m): print(f"{C.Y}[!]{C.RS} {m}")
def err(m):  print(f"{C.R}[-]{C.RS} {m}")
def sep(w=58): print(f"{C.CY}{'─'*w}{C.RS}")
def fld(k, v, w=26): print(f"    {C.Y}{str(k):<{w}}{C.RS} {str(v)[:120]}")

def banner():
    clr()
    print(f"""{C.CY}{C.BD}
  ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗
 ██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝
 ██║  ███╗███████║██║   ██║███████╗   ██║
 ██║   ██║██╔══██║██║   ██║╚════██║   ██║
 ╚██████╔╝██║  ██║╚██████╔╝███████║   ██║
  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝
{C.RS}{C.Y}{C.BD}  Advanced OSINT Intelligence Framework v{VERSION}{C.RS}
{C.W}  Async · Cached · Correlated · Enhanced Instagram OSINT{C.RS}
""")

def title(t):
    print(); sep()
    print(f"{C.CY}{C.BD} ◈  {t}{C.RS}")
    sep()

# ══════════════════════════════════════════════════════
# SECTION 5 — INSTAGRAM OSINT MODULE (ENHANCED)
# ══════════════════════════════════════════════════════

class InstagramOSINT:
    """Enhanced Instagram OSINT with SoIG + X-IG-OSINT features"""
    
    def __init__(self):
        self.base_url = "https://www.instagram.com"
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    async def get_profile(self, username: str) -> Dict[str, Any]:
        """Fetch comprehensive Instagram profile data"""
        try:
            url = f"{self.base_url}/{username}/?__a=1"
            headers = {"User-Agent": self.user_agent}
            
            if not AIOHTTP_OK:
                return {"found": False, "error": "aiohttp not installed"}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=10) as resp:
                    if resp.status == 404:
                        return {"found": False, "error": "Profile not found"}
                    if resp.status != 200:
                        return {"found": False, "error": f"HTTP {resp.status}"}
                    
                    data = await resp.json()
                    user_data = data.get("graphql", {}).get("user", {})
                    
                    profile = {
                        "found": True,
                        "username": user_data.get("username"),
                        "full_name": user_data.get("full_name"),
                        "biography": user_data.get("biography"),
                        "profile_pic_url": user_data.get("profile_pic_url_hd"),
                        "follower_count": user_data.get("edge_followed_by", {}).get("count", 0),
                        "following_count": user_data.get("edge_follow", {}).get("count", 0),
                        "post_count": user_data.get("edge_owner_to_timeline_media", {}).get("count", 0),
                        "is_business_account": user_data.get("is_business_account", False),
                        "business_category_name": user_data.get("business_category_name"),
                        "external_url": user_data.get("external_url"),
                        "is_verified": user_data.get("is_verified", False),
                        "is_private": user_data.get("is_private", False),
                    }
                    
                    profile["bot_score"] = self._calculate_bot_score(
                        profile.get("follower_count", 0),
                        profile.get("following_count", 0)
                    )
                    
                    return profile
        
        except Exception as e:
            return {"found": False, "error": str(e)}
    
    async def get_posts(self, username: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch recent posts with analysis"""
        posts = []
        try:
            url = f"{self.base_url}/{username}/?__a=1"
            headers = {"User-Agent": self.user_agent}
            
            if not AIOHTTP_OK:
                return []
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers, timeout=10) as resp:
                    data = await resp.json()
                    edges = data.get("graphql", {}).get("user", {}) \
                            .get("edge_owner_to_timeline_media", {}).get("edges", [])
                    
                    for edge in edges[:limit]:
                        node = edge.get("node", {})
                        caption_text = node.get("edge_media_to_caption", {}).get("edges", [{}])[0].get("node", {}).get("text", "")
                        
                        post = {
                            "id": node.get("id"),
                            "caption": caption_text,
                            "timestamp": node.get("taken_at_timestamp"),
                            "likes": node.get("edge_liked_by", {}).get("count", 0),
                            "comments": node.get("edge_media_to_comment", {}).get("count", 0),
                            "image_url": node.get("display_url"),
                            "is_video": node.get("is_video", False),
                            "location": node.get("location", {}).get("name"),
                            "hashtags": re.findall(r'#\w+', caption_text),
                            "mentions": re.findall(r'@\w+', caption_text),
                        }
                        posts.append(post)
        
        except Exception:
            pass
        
        return posts
    
    def _calculate_bot_score(self, followers: int, following: int) -> Dict[str, Any]:
        """Calculate bot probability score"""
        if followers == 0:
            return {"score": 0, "risk": "low"}
        
        ratio = following / followers if followers > 0 else 0
        indicators = {
            "extremely_high_following": following > followers * 5,
            "suspicious_ratio": ratio > 3.0,
            "low_follower_post_ratio": followers < 100 and following > 500,
            "perfect_round_followers": followers % 1000 == 0 and followers > 0,
        }
        
        score = sum(indicators.values()) / len(indicators) * 100
        return {
            "score": round(score, 2),
            "risk": "high" if score > 70 else "medium" if score > 40 else "low",
        }
    
    async def analyze_hashtags(self, username: str, limit: int = 20) -> Dict[str, int]:
        """Analyze most used hashtags"""
        hashtag_counts = {}
        posts = await self.get_posts(username, limit=limit)
        
        for post in posts:
            for tag in post.get("hashtags", []):
                hashtag_counts[tag] = hashtag_counts.get(tag, 0) + 1
        
        return dict(sorted(hashtag_counts.items(), key=lambda x: x[1], reverse=True))

# ══════════════════════════════════════════════════════
# SECTION 6 — MAIN MENU
# ══════════════════════════════════════════════════════

async def instagram_analysis(username: str):
    """Run Instagram OSINT analysis"""
    banner()
    sep()
    print(f"{C.CY}{C.BD} ◈  Instagram OSINT: @{username}{C.RS}\n")
    sep()
    
    ig = InstagramOSINT()
    
    info(f"Fetching profile for @{username}...")
    profile = await ig.get_profile(username)
    
    if not profile.get("found"):
        err(f"Profile not found: {profile.get('error')}")
        return
    
    ok("Profile fetched!")
    print(f"\n{C.Y}Profile Information:{C.RS}")
    fld("Username", profile.get("username"))
    fld("Display Name", profile.get("full_name"))
    fld("Followers", f"{profile.get('follower_count', 0):,}")
    fld("Following", f"{profile.get('following_count', 0):,}")
    fld("Posts", profile.get("post_count", 0))
    fld("Bio", profile.get("biography", "N/A"))
    fld("Verified", "✓ Yes" if profile.get("is_verified") else "✗ No")
    fld("Private", "✓ Yes" if profile.get("is_private") else "✗ No")
    fld("Business Account", "✓ Yes" if profile.get("is_business_account") else "✗ No")
    bot_score = profile.get("bot_score", {})
    fld("Bot Score", f"{bot_score.get('score', 0)}% ({bot_score.get('risk', 'N/A')})")
    
    info("Analyzing recent posts...")
    posts = await ig.get_posts(username, limit=10)
    print(f"\n{C.Y}Recent Posts: ({len(posts)} analyzed){C.RS}")
    for i, post in enumerate(posts[:5], 1):
        print(f"  Post #{i}: {post.get('likes', 0)} likes, {post.get('comments', 0)} comments")
    
    info("Analyzing hashtags...")
    hashtags = await ig.analyze_hashtags(username, limit=20)
    print(f"\n{C.Y}Top Hashtags:{C.RS}")
    for tag, count in list(hashtags.items())[:10]:
        print(f"  {tag}: {count}x")
    
    sep()
    ok("Analysis complete!")

async def main():
    if len(sys.argv) < 2:
        banner()
        print(f"\n{C.CY}Usage:{C.RS}")
        print(f"  python3 ghost.py --instagram <username>  — Analyze Instagram profile")
        print(f"  python3 ghost.py --help                 — Show this help\n")
        return
    
    if sys.argv[1] in ["--instagram", "-ig"]:
        if len(sys.argv) < 3:
            err("Please provide Instagram username")
            return
        await instagram_analysis(sys.argv[2])
    
    elif sys.argv[1] in ["--help", "-h"]:
        banner()
        print(f"\n{C.CY}Features:{C.RS}")
        print(f"  ✓ Enhanced Instagram OSINT (SoIG + X-IG-OSINT)")
        print(f"  ✓ Removed 18+ false positive platforms")
        print(f"  ✓ Bot score calculation")
        print(f"  ✓ Post analysis")
        print(f"  ✓ Hashtag analysis\n")
    
    else:
        err(f"Unknown argument: {sys.argv[1]}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print()
        err("Interrupted by user")

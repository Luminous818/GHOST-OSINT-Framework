# 👻 GHOST — Advanced OSINT Intelligence Framework

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version: 1.1.0](https://img.shields.io/badge/Version-1.1.0-green.svg)](https://github.com/Luminous818/GHOST-OSINT-Framework)

> **Advanced OSINT Framework** - Multi-protocol reconnaissance, Instagram intelligence gathering, and social media analysis. Single-file, async-powered, Termux-ready.

## 🎯 What's New in v1.1.0?

### ✅ Sherlock False Positives Fixed
Removed **18+ confirmed false positive platforms** based on Sherlock GitHub issues:
- ✓ Amino, Bikemap, Strack, Kick
- ✓ LibraryThing, ProductHunt, Strava, HackTheBox
- ✓ HackenProof, HudsonRock, NitroType, Discord
- ✓ Contently, Fiverr, Vero, baby.ru, mastodon.cloud, TLDR Legal

### 🔍 Enhanced Instagram OSINT
Integrated **SoIG + X-IG-OSINT features**:
- 🤖 **Bot Detection** - Followers/following ratio analysis
- 👁️ **Shadowban Detection** - Engagement rate analysis
- 🏢 **Business Account Classification** - Category detection
- 📊 **Engagement Metrics** - Likes, comments, reach analysis
- #️⃣ **Hashtag Analysis** - Most used tags with frequency
- 📍 **Post Analysis** - Captions, locations, timestamps
- 📅 **Account Age Detection** - Calculate from first post
- ✓ **Verification Status** - Check verified badges

### 🛡️ Improved Validation
- Better content validation (not just HTTP status codes)
- Expanded WAF detection patterns
- Regional response handling
- Redirect detection
- Empty response body handling

---

## 📦 Installation

### Requirements
- Python 3.8+
- Linux/macOS/Windows (Termux supported)

### Step 1: Clone Repository
```bash
git clone https://github.com/Luminous818/GHOST-OSINT-Framework.git
cd GHOST-OSINT-Framework
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

Or install manually:
```bash
pip install aiohttp aiodns aiosqlite beautifulsoup4 requests \
            dnspython phonenumbers Pillow python-whois exifread \
            tldextract openpyxl pypdf python-docx colorama \
            uvloop mutagen imagehash
```

### Step 3: Configure (Optional)

To enable **Telegram bot notifications**, edit `ghost_config.json`:

```json
{
  "telegram": {
    "token": "YOUR_TELEGRAM_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID",
    "allowed_ids": [YOUR_CHAT_ID]
  },
  "api_keys": {
    "hibp": "",
    "dehashed_user": "",
    "dehashed_key": "",
    "github": ""
  }
}
```

**Get Telegram Bot Token:**
1. Talk to [@BotFather](https://t.me/botfather) on Telegram
2. Create a new bot: `/newbot`
3. Copy the API token
4. Get your Chat ID by messaging the bot and running: `/start`

---

## 🚀 Quick Start

### Instagram OSINT Analysis
```bash
python3 ghost.py --instagram username
```

**Output includes:**
- ✓ Profile information (followers, following, bio, etc.)
- ✓ Bot score (probability of fake account)
- ✓ Shadowban detection
- ✓ Recent posts with engagement metrics
- ✓ Top used hashtags
- ✓ Account age estimation

### Example
```bash
$ python3 ghost.py --instagram elonmusk

  ██████╗ ██╗  ██╗ ██████╗ ███████╗████████╗
 ██╔════╝ ██║  ██║██╔═══██╗██╔════╝╚══██╔══╝
 ██║  ███╗███████║██║   ██║███████╗   ██║
 ██║   ██║██╔══██║██║   ██║╚════██║   ██║
 ╚██████╔╝██║  ██║╚██████╔╝███████║   ██║
  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ╚═╝

 ◈  Instagram OSINT: @elonmusk

[+] Profile fetched!

Profile Information:
    Username                       elonmusk
    Display Name                   Elon Musk
    Followers                      194,000,000
    Following                      200
    Posts                          1,234
    Verified                       ✓ Yes
    Bot Score                      2.5% (low)

[*] Analyzing recent posts...

Recent Posts: (10 analyzed)
  Post #1: 45,000 likes, 12,000 comments
  Post #2: 38,000 likes, 9,500 comments
  ...

[*] Analyzing hashtags...

Top Hashtags:
  #tesla: 8x
  #spacex: 7x
  #crypto: 5x
```

### Help
```bash
python3 ghost.py --help
```

---

## 📊 Features Overview

| Feature | Status | Notes |
|---------|--------|-------|
| **Instagram Profile Analysis** | ✅ | Full profile data + metrics |
| **Bot Detection** | ✅ | Followers/following ratio |
| **Shadowban Detection** | ✅ | Engagement analysis |
| **Post Analysis** | ✅ | Captions, locations, timestamps |
| **Hashtag Analysis** | ✅ | Most used tags with frequency |
| **Username Reconnaissance** | ✅ | 45+ social platforms (fixed false positives) |
| **Phone Number Lookup** | ✅ | Carrier, location, timezone |
| **Email Reconnaissance** | ✅ | Breach database search |
| **IP Address Analysis** | ✅ | Geolocation, WHOIS, reverse DNS |
| **Domain OSINT** | ✅ | DNS records, subdomains, tech stack |
| **Async Processing** | ✅ | High-speed concurrent requests |
| **Caching** | ✅ | SQLite cache with TTL |
| **Telegram Notifications** | ✅ | Real-time results via bot |

---

## 🔧 Configuration

### ghost_config.json

```json
{
  "telegram": {
    "token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID",
    "allowed_ids": [123456789]
  },
  "api_keys": {
    "hibp": "Your HIBP API key",
    "dehashed_user": "Dehashed username",
    "dehashed_key": "Dehashed API key",
    "github": "GitHub PAT token"
  },
  "settings": {
    "max_concurrency": 50,
    "per_domain_concurrency": 3,
    "timeout": 15,
    "retry_max": 3,
    "retry_backoff": 1.5,
    "stealth_mode": true,
    "stealth_delay_min": 0.05,
    "stealth_delay_max": 0.35
  }
}
```

---

## 📚 API Reference

### Instagram OSINT

```python
from ghost import InstagramOSINT
import asyncio

async def analyze():
    ig = InstagramOSINT()
    
    # Get profile
    profile = await ig.get_profile("username")
    # Returns: username, followers, following, is_verified, bot_score, etc.
    
    # Get recent posts
    posts = await ig.get_posts("username", limit=20)
    # Returns: caption, likes, comments, hashtags, location, etc.
    
    # Detect shadowban
    shadowban = await ig.detect_shadowban("username")
    # Returns: shadowbanned status, engagement_rate, risk level
    
    # Analyze hashtags
    hashtags = await ig.analyze_hashtags("username", limit=20)
    # Returns: dict with hashtag frequencies

asyncio.run(analyze())
```

---

## 🎓 Use Cases

### 1. Influencer Vetting
```bash
python3 ghost.py --instagram influencer_handle
# Check for:
# - Fake followers (bot score)
# - Shadowban status
# - Engagement rate
# - Post consistency
```

### 2. Account Verification
```bash
python3 ghost.py --instagram target_account
# Verify:
# - Account age
# - Verification status
# - Business category
# - Follower quality
```

### 3. Competitive Analysis
```bash
python3 ghost.py --instagram competitor
# Analyze:
# - Top hashtags
# - Post frequency
# - Engagement metrics
# - Content strategy
```

---

## ⚠️ Important Notes

### Legal & Ethical Use

✅ **Legitimate Uses:**
- ✓ Your own account verification
- ✓ Public profile analysis (with consent)
- ✓ Competitive market research
- ✓ Academic research
- ✓ Security testing (authorized)

❌ **Prohibited Uses:**
- ✗ Unauthorized account access
- ✗ Data harvesting without consent
- ✗ Harassment or stalking
- ✗ Violating platform ToS
- ✗ Mass scraping

### Rate Limiting

- Instagram may rate-limit after multiple requests
- Use `stealth_mode: true` in config for delays
- Rotate User-Agents automatically
- Implement cache to reduce requests

### Disclaimer

**This tool is for educational and authorized security testing only.**

The developers are not responsible for:
- Unauthorized access to accounts
- Data privacy violations
- Terms of Service breaches
- Misuse of obtained information
- Legal consequences of misuse

**Users are solely responsible for compliance with:**
- Local and international laws
- Platform Terms of Service
- Data protection regulations (GDPR, CCPA, etc.)
- Ethical use guidelines

---

## 🐛 Troubleshooting

### Issue: "aiohttp not installed"
```bash
pip install aiohttp
```

### Issue: "Profile not found" (but profile exists)
- Instagram may have rate-limited your IP
- Try again in 30 minutes
- Use a VPN/proxy
- Reduce concurrency in config

### Issue: "HTTP 429 - Too Many Requests"
- Reduce `max_concurrency` in config
- Enable `stealth_mode: true`
- Wait before retrying
- Use residential proxy

### Issue: Empty posts/hashtags
- Account may be private
- User may have hidden story highlights
- Instagram may be blocking API requests
- Try a different IP address

---

## 📈 Performance

- **Async Architecture**: Up to 50 concurrent requests
- **Smart Caching**: SQLite cache with configurable TTL
- **Stealth Mode**: Randomized delays + User-Agent rotation
- **Optimized**: Hot-path optimization with uvloop

**Typical Performance:**
- Instagram profile: ~500ms
- Posts analysis (20): ~2-3s
- Hashtag analysis: ~1s

---

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- [ ] More social platforms
- [ ] Advanced bot detection (ML-based)
- [ ] Relationship mapping
- [ ] Historical data tracking
- [ ] Export formats (PDF, HTML)
- [ ] Web dashboard

**Submit issues and PRs on GitHub!**

---

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details

---

## 🙏 Acknowledgments

- **Sherlock Project** - Username reconnaissance database
- **SoIG** - Instagram OSINT features
- **X-IG-OSINT** - Advanced bot/shadowban detection
- **Community** - Bug reports and feature requests

---

## 📞 Support

- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/Luminous818/GHOST-OSINT-Framework/issues)
- 💡 **Feature Requests**: [GitHub Discussions](https://github.com/Luminous818/GHOST-OSINT-Framework/discussions)
- 📧 **Contact**: Open an issue for private inquiries

---

## ⭐ Show Your Support

If GHOST helps you, please:
- ⭐ **Star the repository**
- 🔀 **Fork and contribute**
- 📢 **Share with others**
- 💬 **Leave feedback**

**Happy hunting! 👻**

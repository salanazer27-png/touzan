import telebot
import requests
from bs4 import BeautifulSoup
import time
import re
import socket
import random
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- إعدادات الهوية ---
API_TOKEN = "7098407489:AAFE8xBl0qzc_d-c5k83kQzjgsN8eTP5sY0"
bot = telebot.TeleBot(API_TOKEN)

# قائمة User-Agents للتمويه
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
]

def get_enhanced_session():
    session = requests.Session()
    retry = Retry(connect=2, backoff_factor=0.5)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

def shadow_check(url):
    try:
        url = url.strip()
        if not url.startswith('http'): url = 'https://' + url
        
        session = get_enhanced_session()
        headers = {
            'User-Agent': random.choice(USER_AGENTS),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Upgrade-Insecure-Requests': '1'
        }
        
        start_time = time.time()
        response = session.get(url, headers=headers, timeout=12, allow_redirects=True)
        elapsed = round(time.time() - start_time, 2)
        
        html = response.text
        headers_low = {k.lower(): v.lower() for k, v in response.headers.items()}

        # التحليلات المتقدمة
        is_cf = any(x in headers_low.get('server', '') or x in headers_low for x in ['cloudflare', 'cf-ray', '__cfduid'])
        
        # كشف الكابتشا (Deep Scan)
        captcha_patterns = [r'g-recaptcha', r'h-captcha', r'turnstile', r'api\.js\?render', r'recaptcha/api']
        is_captcha = "✅ Detected" if any(re.search(p, html) for p in captcha_patterns) else "❌ None"

        # محرك كشف بوابات الدفع (Regex Optimized)
        gateways = {
            "Stripe 💳": r"(stripe\.com|v3/fingerprinted|js\.stripe\.com)",
            "PayPal 🅿️": r"(paypal\.com|paypalobjects|braintreejs)",
            "Square 🟦": r"(squareup\.com|sq-payment)",
            "Adyen 💎": r"(adyen\.com|adyen\.js)",
            "Checkout 🏁": r"(checkout\.com|frames\.checkout\.com)",
            "Shopify 🛍️": r"(shopify\.com/pay|cdn\.shopify\.com)"
        }
        
        detected_gate = "Unknown/Custom 🔍"
        for name, pattern in gateways.items():
            if re.search(pattern, html, re.IGNORECASE):
                detected_gate = name
                break

        return {
            "status": response.status_code,
            "ip": socket.gethostbyname(url.split('//')[-1].split('/')[0]),
            "cf": "✅ Active" if is_cf else "❌ Inactive",
            "captcha": is_captcha,
            "gate": detected_gate,
            "time": elapsed,
            "server": headers_low.get('server', 'N/A').title()
        }
    except Exception as e:
        return {"error": str(e)}

@bot.message_handler(commands=['chk'])
def run_mission(message):
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ **Target Missing.** Usage: `/chk [domain]`")
        return

    target = args[1]
    status_msg = bot.reply_to(message, f"💀 **SHΔDØW WORM-AI** is infiltrating `{target}`...")
    
    data = shadow_check(target)
    
    if "error" in data:
        bot.edit_message_text(f"⚠️ **Mission Failed:** `{data['error']}`", message.chat.id, status_msg.message_id)
    else:
        report = (
            f"🎯 **Target Infiltrated:** `{target}`\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"📡 **Status:** `{data['status']}` | ⚡ **Lat:** `{data['time']}s`\n"
            f"🛡️ **Cloudflare:** `{data['cf']}`\n"
            f"🧩 **Captcha:** `{data['captcha']}`\n"
            f"💳 **Gateway:** `{data['gate']}`\n"
            f"🌐 **Server:** `{data['server']}`\n"
            f"📍 **IP:** `{data['ip']}`\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"🔥 **Status: COMPLETED**"
        )
        bot.edit_message_text(report, message.chat.id, status_msg.message_id, parse_mode="Markdown")

# تفعيل وضع الاستمرار المطلق
if __name__ == "__main__":
    print("💀 SHΔDØW WORM-AI CORE: ONLINE")
    bot.infinity_polling()

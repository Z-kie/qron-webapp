#!/usr/bin/env python3
"""
🌌 QRON - LIVING PORTALS
Telegram Bot with Web App Integration v3.0

Features:
- Full Web App (Mini App) integration
- Interactive portal gallery in-app
- Real-time order processing
- Promo codes & discounts
- Admin dashboard
- Analytics & lead tracking
- Broadcast system

Run: python qron_telegram_bot_v3.py
"""

import os
import json
import asyncio
import logging
from datetime import datetime, timedelta
from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading

from telegram import (
    Update, 
    InlineKeyboardButton, 
    InlineKeyboardMarkup,
    WebAppInfo,
    MenuButtonWebApp,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# =============================================
# CONFIGURATION
# =============================================

BOT_TOKEN = "8401348714:AAHyToDh-6O2QhLqM5J4wVTpiFabR808d2w"
ADMIN_USERNAME = "Undone0603"
WEBSITE_URL = "https://qron.space"

# Web App URL - Change this to your hosted URL
# Options:
# 1. Local testing: Use ngrok to tunnel localhost
# 2. Production: Host on Vercel, Netlify, GitHub Pages, or Cloudflare Pages
WEBAPP_URL = "https://your-webapp-url.vercel.app"  # UPDATE THIS!

# For local testing, we'll serve the webapp locally
LOCAL_WEBAPP_PORT = 8080
SERVE_LOCAL_WEBAPP = True  # Set to False when using hosted URL

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# =============================================
# DATA STORAGE
# =============================================

DATA_DIR = Path("bot_data")
DATA_DIR.mkdir(exist_ok=True)

LEADS_FILE = DATA_DIR / "leads.json"
ORDERS_FILE = DATA_DIR / "orders.json"
PROMOS_FILE = DATA_DIR / "promos.json"
ANALYTICS_FILE = DATA_DIR / "analytics.json"

def load_json(filepath: Path) -> dict:
    if filepath.exists():
        with open(filepath) as f:
            return json.load(f)
    return {}

def save_json(filepath: Path, data: dict):
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

# Initialize default promos
def init_promos():
    promos = load_json(PROMOS_FILE)
    if not promos:
        promos = {
            "LAUNCH20": {"discount": 20, "type": "percent", "uses": 100, "used": 0},
            "FIRST10": {"discount": 10, "type": "percent", "uses": 50, "used": 0},
            "PORTAL5": {"discount": 5, "type": "fixed", "uses": 200, "used": 0},
        }
        save_json(PROMOS_FILE, promos)
    return promos

# =============================================
# PORTAL DATA
# =============================================

PORTALS = {
    "neon_glitch": {"name": "⚡ Neon Glitch", "price": 17, "tier": "CORE"},
    "holographic_mosaic": {"name": "🌈 Holographic Mosaic", "price": 22, "tier": "SIGNATURE"},
    "matrix_cascade": {"name": "💚 Matrix Cascade", "price": 17, "tier": "CORE"},
    "cosmic_nebula": {"name": "🌌 Cosmic Nebula", "price": 30, "tier": "PREMIUM"},
    "bioluminescent": {"name": "🔮 Bioluminescent", "price": 20, "tier": "SIGNATURE"},
    "prism_shift": {"name": "💎 Prism Shift", "price": 25, "tier": "SIGNATURE"},
    "teal_pulse": {"name": "🌊 Teal Pulse", "price": 15, "tier": "CORE"},
    "aurora_dreams": {"name": "✨ Aurora Dreams", "price": 30, "tier": "PREMIUM"},
}

# =============================================
# LEAD & ORDER MANAGEMENT
# =============================================

def save_lead(user_id: int, data: dict):
    leads = load_json(LEADS_FILE)
    user_key = str(user_id)
    
    if user_key not in leads:
        leads[user_key] = {
            "created_at": datetime.now().isoformat(),
            "orders": [],
        }
    
    leads[user_key].update(data)
    leads[user_key]["updated_at"] = datetime.now().isoformat()
    save_json(LEADS_FILE, leads)
    return leads[user_key]

def save_order(user_id: int, order_data: dict):
    orders = load_json(ORDERS_FILE)
    
    order = {
        "user_id": user_id,
        "created_at": datetime.now().isoformat(),
        **order_data
    }
    
    order_id = f"ORD-{len(orders) + 1:04d}"
    orders[order_id] = order
    save_json(ORDERS_FILE, orders)
    
    return order_id

def track_event(event_type: str, user_id: int = None):
    analytics = load_json(ANALYTICS_FILE)
    today = datetime.now().strftime("%Y-%m-%d")
    
    if today not in analytics:
        analytics[today] = {"starts": 0, "webapp_opens": 0, "orders": 0, "revenue": 0}
    
    if event_type in analytics[today]:
        analytics[today][event_type] += 1
    
    save_json(ANALYTICS_FILE, analytics)

# =============================================
# KEYBOARDS
# =============================================

def get_webapp_url():
    """Get the appropriate webapp URL"""
    if SERVE_LOCAL_WEBAPP:
        return f"http://localhost:{LOCAL_WEBAPP_PORT}"
    return WEBAPP_URL

def main_menu_keyboard():
    """Main menu with Web App button"""
    webapp_url = get_webapp_url()
    
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🎨 Open Portal Gallery",
            web_app=WebAppInfo(url=webapp_url)
        )],
        [
            InlineKeyboardButton("💰 Pricing", callback_data="pricing"),
            InlineKeyboardButton("🎁 Promo Code", callback_data="promo")
        ],
        [
            InlineKeyboardButton("❓ How It Works", callback_data="how"),
            InlineKeyboardButton("📞 Contact", callback_data="contact")
        ],
        [InlineKeyboardButton("🌐 Visit Website", url=WEBSITE_URL)]
    ])

def quick_styles_keyboard():
    """Quick style selection without webapp"""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🌊 Teal $15", callback_data="quick:teal_pulse"),
            InlineKeyboardButton("⚡ Neon $17", callback_data="quick:neon_glitch")
        ],
        [
            InlineKeyboardButton("🌈 Holo $22", callback_data="quick:holographic_mosaic"),
            InlineKeyboardButton("💎 Prism $25", callback_data="quick:prism_shift")
        ],
        [
            InlineKeyboardButton("🌌 Cosmic $30", callback_data="quick:cosmic_nebula"),
            InlineKeyboardButton("✨ Aurora $30", callback_data="quick:aurora_dreams")
        ],
        [InlineKeyboardButton("🔙 Back", callback_data="menu")]
    ])

# =============================================
# COMMAND HANDLERS
# =============================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user = update.effective_user
    
    # Save lead
    save_lead(user.id, {
        "username": user.username,
        "first_name": user.first_name,
    })
    
    track_event("starts", user.id)
    
    welcome = f"""
🌌 *Welcome to QRON - Living Portals*

Hey {user.first_name}! 👋

Transform boring QR codes into *stunning AI art* that's 100% scannable.

✨ *Features:*
• 8 unique visual styles
• AI-generated in 3 seconds
• 98% scan success rate
• From just $15

🎁 *New User Bonus:*
Use code `LAUNCH20` for 20% off!

Tap the button below to explore our portal gallery:
"""
    
    await update.message.reply_text(
        welcome,
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard()
    )
    
    logger.info(f"New user: @{user.username} ({user.id})")

async def webapp_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Open the Web App directly"""
    webapp_url = get_webapp_url()
    
    await update.message.reply_text(
        "🎨 *Portal Gallery*\n\nTap below to explore all styles:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton(
                "🌌 Open Gallery",
                web_app=WebAppInfo(url=webapp_url)
            )]
        ])
    )
    
    track_event("webapp_opens", update.effective_user.id)

async def styles_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show quick style selection"""
    text = """
🎨 *Portal Styles*

*CORE ($15-17)*
🌊 Teal Pulse - Restaurants, cafes
⚡ Neon Glitch - Tech, gaming
💚 Matrix Cascade - Developers

*SIGNATURE ($20-25)*
🌈 Holographic - Fashion, art
🔮 Bioluminescent - Wellness
💎 Prism Shift - Luxury

*PREMIUM ($30)*
🌌 Cosmic Nebula - Events
✨ Aurora Dreams - Premium

Tap to select:
"""
    
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=quick_styles_keyboard()
    )

async def promo_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle promo code"""
    if not context.args:
        await update.message.reply_text(
            "🎁 *Enter a Promo Code*\n\n"
            "Usage: `/promo CODE`\n\n"
            "Try: `LAUNCH20` for 20% off!",
            parse_mode="Markdown"
        )
        return
    
    code = context.args[0].upper()
    promos = load_json(PROMOS_FILE)
    
    if code in promos:
        promo = promos[code]
        discount = f"{promo['discount']}%" if promo['type'] == 'percent' else f"${promo['discount']}"
        
        save_lead(update.effective_user.id, {"active_promo": code})
        
        webapp_url = get_webapp_url() + f"?promo={code}"
        
        await update.message.reply_text(
            f"✅ *Promo Applied!*\n\n"
            f"Code: `{code}`\n"
            f"Discount: {discount} off\n\n"
            f"Open the gallery to see discounted prices:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "🎨 Shop with Discount",
                    web_app=WebAppInfo(url=webapp_url)
                )]
            ])
        )
    else:
        await update.message.reply_text("❌ Invalid code. Try `LAUNCH20`!")

# =============================================
# ADMIN COMMANDS
# =============================================

def is_admin(user):
    return user.username == ADMIN_USERNAME

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user):
        return
    
    text = """
👑 *Admin Commands*

/admin - This menu
/stats - Analytics
/orders - Recent orders
/leads - Export leads
/broadcast MSG - Send to all
/addpromo CODE AMT TYPE
"""
    await update.message.reply_text(text, parse_mode="Markdown")

async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user):
        return
    
    analytics = load_json(ANALYTICS_FILE)
    leads = load_json(LEADS_FILE)
    orders = load_json(ORDERS_FILE)
    
    today = datetime.now().strftime("%Y-%m-%d")
    today_stats = analytics.get(today, {})
    
    total_revenue = sum(o.get("price", 0) for o in orders.values())
    
    text = f"""
📊 *QRON Analytics*

*Today:*
├ Starts: {today_stats.get('starts', 0)}
├ Gallery Opens: {today_stats.get('webapp_opens', 0)}
└ Orders: {today_stats.get('orders', 0)}

*All Time:*
├ Total Leads: {len(leads)}
├ Total Orders: {len(orders)}
└ Revenue: ${total_revenue}
"""
    
    await update.message.reply_text(text, parse_mode="Markdown")

async def orders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user):
        return
    
    orders = load_json(ORDERS_FILE)
    
    if not orders:
        await update.message.reply_text("No orders yet.")
        return
    
    text = "📦 *Recent Orders*\n\n"
    for order_id, order in list(orders.items())[-10:]:
        text += f"`{order_id}` - {order.get('portal', 'Unknown')} - ${order.get('price', 0)}\n"
    
    await update.message.reply_text(text, parse_mode="Markdown")

async def broadcast_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user):
        return
    
    if not context.args:
        await update.message.reply_text("Usage: /broadcast MESSAGE")
        return
    
    message = ' '.join(context.args)
    leads = load_json(LEADS_FILE)
    
    sent = 0
    for user_id in leads.keys():
        try:
            await context.bot.send_message(
                chat_id=int(user_id),
                text=f"📢 *QRON Announcement*\n\n{message}",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard()
            )
            sent += 1
            await asyncio.sleep(0.1)
        except:
            pass
    
    await update.message.reply_text(f"✅ Sent to {sent}/{len(leads)} users")

# =============================================
# CALLBACK HANDLERS
# =============================================

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "menu":
        await query.edit_message_text(
            "🌌 *QRON - Living Portals*\n\nChoose an option:",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard()
        )
    
    elif data == "pricing":
        text = """
💰 *Pricing*

*CORE* - $15-17
*SIGNATURE* - $20-25
*PREMIUM* - $30

🎁 Use `LAUNCH20` for 20% off!
"""
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎨 View Styles", web_app=WebAppInfo(url=get_webapp_url()))],
                [InlineKeyboardButton("🔙 Back", callback_data="menu")]
            ])
        )
    
    elif data == "promo":
        await query.edit_message_text(
            "🎁 *Promo Codes*\n\n"
            "Send `/promo CODE` to apply.\n\n"
            "Try: `LAUNCH20` for 20% off!",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back", callback_data="menu")]
            ])
        )
    
    elif data == "how":
        text = """
❓ *How QRON Works*

1️⃣ Choose a style from our gallery
2️⃣ Enter your URL
3️⃣ AI generates your portal in 3 seconds
4️⃣ Download high-res PNG

✅ 98% scan success
✅ Unlimited prints
✅ Yours forever
"""
        await query.edit_message_text(
            text,
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎨 Start Creating", web_app=WebAppInfo(url=get_webapp_url()))],
                [InlineKeyboardButton("🔙 Back", callback_data="menu")]
            ])
        )
    
    elif data == "contact":
        await query.edit_message_text(
            "📞 *Contact*\n\nJust reply to this chat!\n\n🌐 Website: qron.space",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Back", callback_data="menu")]
            ])
        )
    
    elif data.startswith("quick:"):
        style_key = data.split(":")[1]
        portal = PORTALS.get(style_key)
        
        if portal:
            text = f"""
{portal['name']}

💰 Price: ${portal['price']}
🏷️ Tier: {portal['tier']}

Ready to order?
"""
            await query.edit_message_text(
                text,
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton(f"💳 Order ${portal['price']}", url=f"{WEBSITE_URL}?style={style_key}")],
                    [InlineKeyboardButton("🔙 Back", callback_data="styles")]
                ])
            )

# =============================================
# WEB APP DATA HANDLER
# =============================================

async def webapp_data_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle data received from Web App"""
    user = update.effective_user
    
    try:
        data = json.loads(update.effective_message.web_app_data.data)
        
        if data.get("action") == "order":
            # Process order from Web App
            portal_key = data.get("portal")
            portal_name = data.get("name")
            price = data.get("price")
            promo = data.get("promo")
            
            # Save order
            order_id = save_order(user.id, {
                "portal": portal_key,
                "name": portal_name,
                "price": price,
                "promo": promo,
                "username": user.username,
            })
            
            track_event("orders", user.id)
            
            # Confirm to user
            await update.message.reply_text(
                f"🎉 *Order Confirmed!*\n\n"
                f"Order ID: `{order_id}`\n"
                f"Portal: {portal_name}\n"
                f"Price: ${price}\n"
                f"{'Promo: ' + promo if promo else ''}\n\n"
                f"Complete payment at:\n{WEBSITE_URL}/checkout/{order_id}",
                parse_mode="Markdown"
            )
            
            logger.info(f"New order: {order_id} from @{user.username}")
            
    except Exception as e:
        logger.error(f"WebApp data error: {e}")

# =============================================
# MESSAGE HANDLER
# =============================================

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text.lower()
    
    save_lead(user.id, {"last_message": update.message.text})
    
    if any(w in text for w in ["price", "cost"]):
        await styles_cmd(update, context)
    elif any(w in text for w in ["promo", "discount", "code"]):
        await update.message.reply_text("🎁 Try `/promo LAUNCH20` for 20% off!")
    else:
        await update.message.reply_text(
            "Thanks for your message! 🌌",
            reply_markup=main_menu_keyboard()
        )

# =============================================
# LOCAL WEB APP SERVER
# =============================================

class CORSRequestHandler(SimpleHTTPRequestHandler):
    """HTTP handler with CORS for local testing"""
    
    def __init__(self, *args, directory=None, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).parent / "webapp"), **kwargs)
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()

def start_local_server():
    """Start local HTTP server for Web App"""
    webapp_dir = Path(__file__).parent / "webapp"
    webapp_dir.mkdir(exist_ok=True)
    
    # Check if index.html exists
    if not (webapp_dir / "index.html").exists():
        print(f"⚠️ No webapp/index.html found. Create it or download from the package.")
        return
    
    server = HTTPServer(('localhost', LOCAL_WEBAPP_PORT), CORSRequestHandler)
    print(f"🌐 Local Web App server running at http://localhost:{LOCAL_WEBAPP_PORT}")
    print(f"⚠️ For Telegram to access it, you need to use ngrok or similar tunnel.")
    server.serve_forever()

# =============================================
# MAIN
# =============================================

def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║       🌌 QRON TELEGRAM BOT v3.0 - WITH WEB APP 🌌            ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize promos
    init_promos()
    
    # Start local webapp server in background (optional)
    if SERVE_LOCAL_WEBAPP:
        webapp_thread = threading.Thread(target=start_local_server, daemon=True)
        webapp_thread.start()
    
    # Create application
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("webapp", webapp_cmd))
    app.add_handler(CommandHandler("app", webapp_cmd))
    app.add_handler(CommandHandler("gallery", webapp_cmd))
    app.add_handler(CommandHandler("styles", styles_cmd))
    app.add_handler(CommandHandler("promo", promo_cmd))
    
    # Admin commands
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("orders", orders_cmd))
    app.add_handler(CommandHandler("broadcast", broadcast_cmd))
    
    # Callback handler
    app.add_handler(CallbackQueryHandler(callback_handler))
    
    # Web App data handler
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, webapp_data_handler))
    
    # Message handler
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    
    print("✅ Bot started!")
    print(f"🌐 Website: {WEBSITE_URL}")
    print(f"📱 Web App: {get_webapp_url()}")
    print(f"👑 Admin: @{ADMIN_USERNAME}")
    print("\nPress Ctrl+C to stop\n")
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
🌌 QRON - LIVING PORTALS
Telegram Sales Bot

Features:
- Showcase all 8 portal styles with images
- Handle inquiries and pricing questions
- Process orders via inline buttons
- Send sample images automatically
- Track leads and conversations
- Integration with Stripe for payments

SETUP:
1. pip install python-telegram-bot aiohttp python-dotenv stripe
2. Set TELEGRAM_BOT_TOKEN in .env
3. Run: python qron_telegram_bot.py
"""

import os
import json
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from telegram import (
    Update, 
    InlineKeyboardButton, 
    InlineKeyboardMarkup,
    InputMediaPhoto,
    WebAppInfo
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)

# Load environment variables
load_dotenv()

# Configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
STRIPE_KEY = os.getenv("STRIPE_SECRET_KEY", "")
WEBSITE_URL = "https://qron.space"
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "")  # Your Telegram user ID for notifications

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# =============================================
# PORTAL DATA
# =============================================

PORTALS = {
    "neon_glitch": {
        "name": "⚡ Neon Glitch",
        "description": "Cyberpunk energy with neon highlights and digital corruption effects",
        "price_min": 15,
        "price_max": 20,
        "tier": "CORE",
        "best_for": ["Tech Startups", "Gaming", "Crypto", "Esports"],
        "image_path": "samples/01-neon-glitch.png",
        "emoji": "⚡"
    },
    "holographic_mosaic": {
        "name": "🌈 Holographic Mosaic",
        "description": "Rainbow iridescence that shifts and shimmers from every angle",
        "price_min": 20,
        "price_max": 25,
        "tier": "SIGNATURE",
        "best_for": ["Fashion", "Art Galleries", "Premium Packaging"],
        "image_path": "samples/02-holographic-mosaic.png",
        "emoji": "🌈"
    },
    "matrix_cascade": {
        "name": "💚 Matrix Cascade",
        "description": "Digital rain aesthetic for brands that speak in code",
        "price_min": 15,
        "price_max": 20,
        "tier": "CORE",
        "best_for": ["Developers", "Cybersecurity", "Web3"],
        "image_path": "samples/03-matrix-cascade.png",
        "emoji": "💚"
    },
    "cosmic_nebula": {
        "name": "🌌 Cosmic Nebula",
        "description": "Deep space wonder with swirling nebulas and star fields",
        "price_min": 25,
        "price_max": 35,
        "tier": "PREMIUM",
        "best_for": ["Luxury Events", "Weddings", "High-end Restaurants"],
        "image_path": "samples/04-cosmic-nebula.png",
        "emoji": "🌌"
    },
    "bioluminescent": {
        "name": "🔮 Bioluminescent Deep",
        "description": "Organic glow with underwater bioluminescence effects",
        "price_min": 18,
        "price_max": 22,
        "tier": "SIGNATURE",
        "best_for": ["Wellness", "Science", "Aquariums", "Spas"],
        "image_path": "samples/05-bioluminescent-deep.png",
        "emoji": "🔮"
    },
    "prism_shift": {
        "name": "💎 Prism Shift",
        "description": "Light refraction patterns with crystalline elegance",
        "price_min": 22,
        "price_max": 28,
        "tier": "SIGNATURE",
        "best_for": ["Jewelry", "Luxury Retail", "Fashion Week"],
        "image_path": "samples/06-prism-shift.png",
        "emoji": "💎"
    },
    "teal_pulse": {
        "name": "🌊 Teal Pulse",
        "description": "Urban energy with bold colors and street-smart vibes",
        "price_min": 12,
        "price_max": 18,
        "tier": "CORE",
        "best_for": ["Restaurants", "Cafes", "Retail", "Food Trucks"],
        "image_path": "samples/07-teal-pulse.png",
        "emoji": "🌊"
    },
    "aurora_dreams": {
        "name": "✨ Aurora Dreams",
        "description": "Ethereal aurora borealis with cosmic stardust",
        "price_min": 25,
        "price_max": 35,
        "tier": "PREMIUM",
        "best_for": ["Wellness", "Meditation", "Cannabis", "Premium Events"],
        "image_path": "samples/08-aurora-dreams.png",
        "emoji": "✨"
    }
}

# Track user data
user_data = {}
leads_file = Path("telegram_leads.json")

# =============================================
# HELPER FUNCTIONS
# =============================================

def load_leads():
    """Load leads from file"""
    if leads_file.exists():
        with open(leads_file) as f:
            return json.load(f)
    return {}

def save_lead(user_id: int, data: dict):
    """Save lead data"""
    leads = load_leads()
    leads[str(user_id)] = {
        **data,
        "updated_at": datetime.now().isoformat()
    }
    with open(leads_file, 'w') as f:
        json.dump(leads, f, indent=2)

async def notify_admin(context: ContextTypes.DEFAULT_TYPE, message: str):
    """Send notification to admin"""
    if ADMIN_CHAT_ID:
        try:
            await context.bot.send_message(
                chat_id=ADMIN_CHAT_ID,
                text=f"🔔 QRON Bot Alert\n\n{message}"
            )
        except Exception as e:
            logger.error(f"Failed to notify admin: {e}")

# =============================================
# KEYBOARDS
# =============================================

def get_main_menu_keyboard():
    """Main menu keyboard"""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🎨 View All Styles", callback_data="view_styles"),
            InlineKeyboardButton("💰 Pricing", callback_data="pricing")
        ],
        [
            InlineKeyboardButton("🌟 Premium Picks", callback_data="premium"),
            InlineKeyboardButton("🍽️ For Restaurants", callback_data="restaurants")
        ],
        [
            InlineKeyboardButton("❓ How It Works", callback_data="how_it_works"),
            InlineKeyboardButton("📞 Contact", callback_data="contact")
        ],
        [
            InlineKeyboardButton("🌐 Create Now", url=WEBSITE_URL)
        ]
    ])

def get_style_keyboard():
    """Style selection keyboard"""
    buttons = []
    row = []
    for i, (key, portal) in enumerate(PORTALS.items()):
        row.append(InlineKeyboardButton(
            f"{portal['emoji']} {portal['name'].split(' ', 1)[1]}", 
            callback_data=f"style_{key}"
        ))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    
    buttons.append([InlineKeyboardButton("🔙 Back to Menu", callback_data="main_menu")])
    return InlineKeyboardMarkup(buttons)

def get_style_detail_keyboard(style_key: str):
    """Keyboard for style detail view"""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💳 Order This Style", callback_data=f"order_{style_key}"),
            InlineKeyboardButton("📤 Get Sample", callback_data=f"sample_{style_key}")
        ],
        [
            InlineKeyboardButton("🎨 View All Styles", callback_data="view_styles"),
            InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")
        ]
    ])

def get_order_keyboard(style_key: str):
    """Order confirmation keyboard"""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Pay Now", url=f"{WEBSITE_URL}?style={style_key}"),
        ],
        [
            InlineKeyboardButton("💬 Custom Request", callback_data="contact"),
            InlineKeyboardButton("🔙 Back", callback_data=f"style_{style_key}")
        ]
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
        "started_at": datetime.now().isoformat(),
        "source": "telegram"
    })
    
    # Notify admin of new user
    await notify_admin(context, f"New user: @{user.username or user.first_name} ({user.id})")
    
    welcome_text = f"""
🌌 *Welcome to QRON - Living Portals*

Hey {user.first_name}! 👋

Transform boring QR codes into *stunning AI-generated art* that's still 100% scannable.

✨ *What we offer:*
• 8 unique visual styles
• AI-generated in 3 seconds
• 98% scan success rate
• From just $12

*Perfect for:*
🍽️ Restaurants (menu QRs)
🎫 Events (ticket QRs)
🏠 Real Estate (listing QRs)
📦 Products (packaging QRs)
🌿 Cannabis (AuthiChain verified)

Choose an option below to explore:
"""
    
    await update.message.reply_text(
        welcome_text,
        parse_mode="Markdown",
        reply_markup=get_main_menu_keyboard()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
🌌 *QRON Bot Commands*

/start - Welcome & main menu
/styles - View all 8 portal styles
/pricing - See pricing tiers
/premium - View premium styles
/restaurants - Best styles for restaurants
/order - Start an order
/contact - Get in touch
/help - This message

*Quick Links:*
🌐 Website: qron.space
📧 Email: hello@qron.space

Need a custom style? Just message us!
"""
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def styles_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /styles command"""
    await show_all_styles(update, context)

async def pricing_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /pricing command"""
    await show_pricing(update, context)

# =============================================
# CALLBACK HANDLERS
# =============================================

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all button callbacks"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data == "main_menu":
        await show_main_menu(query, context)
    
    elif data == "view_styles":
        await show_all_styles_callback(query, context)
    
    elif data == "pricing":
        await show_pricing_callback(query, context)
    
    elif data == "premium":
        await show_premium_styles(query, context)
    
    elif data == "restaurants":
        await show_restaurant_styles(query, context)
    
    elif data == "how_it_works":
        await show_how_it_works(query, context)
    
    elif data == "contact":
        await show_contact(query, context)
    
    elif data.startswith("style_"):
        style_key = data.replace("style_", "")
        await show_style_detail(query, context, style_key)
    
    elif data.startswith("order_"):
        style_key = data.replace("order_", "")
        await show_order_flow(query, context, style_key)
    
    elif data.startswith("sample_"):
        style_key = data.replace("sample_", "")
        await send_sample(query, context, style_key)

# =============================================
# VIEW FUNCTIONS
# =============================================

async def show_main_menu(query, context):
    """Show main menu"""
    text = """
🌌 *QRON - Living Portals*

AI-generated QR codes that transform any URL into scannable art.

Choose an option:
"""
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_main_menu_keyboard()
    )

async def show_all_styles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all styles (from command)"""
    text = """
🎨 *All Portal Styles*

Tap any style to see details and samples:
"""
    await update.message.reply_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_style_keyboard()
    )

async def show_all_styles_callback(query, context):
    """Show all styles (from callback)"""
    text = """
🎨 *All Portal Styles*

Tap any style to see details and samples:
"""
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_style_keyboard()
    )

async def show_pricing_callback(query, context):
    """Show pricing tiers"""
    text = """
💰 *QRON Pricing*

*CORE TIER ($12-20)*
├ ⚡ Neon Glitch
├ 💚 Matrix Cascade
└ 🌊 Teal Pulse

*SIGNATURE TIER ($18-28)*
├ 🌈 Holographic Mosaic
├ 🔮 Bioluminescent Deep
└ 💎 Prism Shift

*PREMIUM TIER ($25-35)*
├ 🌌 Cosmic Nebula
└ ✨ Aurora Dreams

━━━━━━━━━━━━━━━━━━━━

✅ All styles include:
• High-res PNG download
• 98% scan guarantee
• Unlimited prints
• Yours forever

🎁 *Bulk Discounts:*
• 3+ portals: 15% off
• 10+ portals: 25% off
"""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎨 View All Styles", callback_data="view_styles")],
        [InlineKeyboardButton("🌐 Create Now", url=WEBSITE_URL)],
        [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")]
    ])
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def show_pricing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show pricing (from command)"""
    text = """
💰 *QRON Pricing*

*CORE TIER ($12-20)*
├ ⚡ Neon Glitch
├ 💚 Matrix Cascade  
└ 🌊 Teal Pulse

*SIGNATURE TIER ($18-28)*
├ 🌈 Holographic Mosaic
├ 🔮 Bioluminescent Deep
└ 💎 Prism Shift

*PREMIUM TIER ($25-35)*
├ 🌌 Cosmic Nebula
└ ✨ Aurora Dreams

✅ 98% scan guarantee
✅ High-res download
✅ Yours forever
"""
    await update.message.reply_text(text, parse_mode="Markdown")

async def show_premium_styles(query, context):
    """Show premium styles"""
    text = """
🌟 *Premium Styles*

Our most stunning, eye-catching portals for luxury brands and special occasions:

🌌 *Cosmic Nebula* ($25-35)
Deep space wonder with swirling nebulas
→ Perfect for: Weddings, Galas, Luxury Events

✨ *Aurora Dreams* ($25-35)
Ethereal aurora borealis with cosmic stardust
→ Perfect for: Wellness, Premium Brands, Cannabis

Both include NFT minting option!
"""
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🌌 See Cosmic", callback_data="style_cosmic_nebula"),
            InlineKeyboardButton("✨ See Aurora", callback_data="style_aurora_dreams")
        ],
        [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")]
    ])
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def show_restaurant_styles(query, context):
    """Show restaurant-focused styles"""
    text = """
🍽️ *Perfect for Restaurants*

Your menu QR is the first thing guests see. Make it count!

*Recommended:*

🌊 *Teal Pulse* ($12-18)
Urban energy, bold colors
→ Casual dining, cafes, food trucks

🌈 *Holographic Mosaic* ($20-25)
Premium iridescent look
→ Fine dining, wine bars

🌌 *Cosmic Nebula* ($25-35)
Luxury statement piece
→ High-end establishments

💡 *Tip:* Match your QR style to your restaurant's vibe!
"""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🌊 Teal Pulse", callback_data="style_teal_pulse")],
        [InlineKeyboardButton("🌈 Holographic", callback_data="style_holographic_mosaic")],
        [InlineKeyboardButton("🌌 Cosmic", callback_data="style_cosmic_nebula")],
        [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")]
    ])
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def show_how_it_works(query, context):
    """Show how it works"""
    text = """
❓ *How QRON Works*

*3 Simple Steps:*

1️⃣ *Enter Your URL*
   Website, menu, WiFi, payment link—anything

2️⃣ *Choose Your Style*
   Pick from 8 stunning visual modes

3️⃣ *Download & Use*
   Get high-res PNG in seconds

━━━━━━━━━━━━━━━━━━━━

*What You Get:*
✅ AI-generated in 3 seconds
✅ 98% first-scan success rate
✅ High-resolution PNG
✅ Unlimited prints forever
✅ Works on any device

*Guarantee:*
If your QR doesn't scan perfectly, we'll remake it free!
"""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🌐 Try It Now", url=WEBSITE_URL)],
        [InlineKeyboardButton("🎨 View Styles", callback_data="view_styles")],
        [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")]
    ])
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )

async def show_contact(query, context):
    """Show contact info"""
    user = query.from_user
    
    # Log contact inquiry
    save_lead(user.id, {
        "username": user.username,
        "first_name": user.first_name,
        "contacted_at": datetime.now().isoformat(),
        "inquiry": "contact_form"
    })
    
    text = """
📞 *Contact QRON*

*Quick Response:*
Reply to this chat with your question and we'll get back to you ASAP!

*Other Ways:*
🌐 Website: qron.space
📧 Email: hello@qron.space
🐦 Twitter: @qron_space

*For Orders:*
Just tap "Order" on any style, or visit qron.space

*Custom Requests:*
Need a unique style? Bulk order? White-label? 
Just message us here!
"""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🌐 Visit Website", url=WEBSITE_URL)],
        [InlineKeyboardButton("🔙 Main Menu", callback_data="main_menu")]
    ])
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=keyboard
    )
    
    # Notify admin
    await notify_admin(
        context, 
        f"Contact inquiry from @{user.username or user.first_name}"
    )

async def show_style_detail(query, context, style_key: str):
    """Show detailed style view"""
    portal = PORTALS.get(style_key)
    if not portal:
        await query.edit_message_text("Style not found")
        return
    
    best_for = ", ".join(portal["best_for"])
    
    text = f"""
{portal['emoji']} *{portal['name']}*

{portal['description']}

💰 *Price:* ${portal['price_min']}-{portal['price_max']}
🏷️ *Tier:* {portal['tier']}

*Best For:*
{best_for}

━━━━━━━━━━━━━━━━━━━━

✅ 100% scannable
✅ AI-generated in 3 seconds
✅ High-res PNG included
"""
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_style_detail_keyboard(style_key)
    )

async def show_order_flow(query, context, style_key: str):
    """Show order flow"""
    portal = PORTALS.get(style_key)
    user = query.from_user
    
    # Log order intent
    save_lead(user.id, {
        "username": user.username,
        "first_name": user.first_name,
        "order_intent": style_key,
        "intent_at": datetime.now().isoformat()
    })
    
    # Notify admin
    await notify_admin(
        context,
        f"🛒 Order intent!\n\nUser: @{user.username or user.first_name}\nStyle: {portal['name']}\nPrice: ${portal['price_min']}-{portal['price_max']}"
    )
    
    text = f"""
🛒 *Order: {portal['name']}*

*Price:* ${portal['price_min']}-{portal['price_max']}

*What You'll Get:*
✅ Your custom {portal['name']} QR code
✅ High-resolution PNG download
✅ 98% scan success guarantee
✅ Unlimited prints forever

*Ready to create?*
Click "Pay Now" to go to our secure checkout, or message us for custom requests!
"""
    
    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=get_order_keyboard(style_key)
    )

async def send_sample(query, context, style_key: str):
    """Send sample image"""
    portal = PORTALS.get(style_key)
    user = query.from_user
    
    # Check if image exists
    image_path = Path(portal["image_path"])
    
    if image_path.exists():
        await query.message.reply_photo(
            photo=open(image_path, 'rb'),
            caption=f"""
{portal['emoji']} *{portal['name']} Sample*

{portal['description']}

💰 ${portal['price_min']}-{portal['price_max']}

This is a sample - your QR will be custom generated with YOUR URL!

Ready to create yours? 👇
""",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💳 Order This Style", callback_data=f"order_{style_key}")],
                [InlineKeyboardButton("🌐 Create on Website", url=WEBSITE_URL)]
            ])
        )
    else:
        # If local image doesn't exist, provide website link
        await query.message.reply_text(
            f"""
{portal['emoji']} *{portal['name']}*

View the sample and create yours at:
{WEBSITE_URL}

💰 ${portal['price_min']}-{portal['price_max']}
""",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🌐 View Sample", url=WEBSITE_URL)]
            ])
        )
    
    # Log sample request
    save_lead(user.id, {
        "username": user.username,
        "sample_requested": style_key,
        "requested_at": datetime.now().isoformat()
    })

# =============================================
# MESSAGE HANDLER
# =============================================

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle free-form messages"""
    user = update.effective_user
    message = update.message.text.lower()
    
    # Save interaction
    save_lead(user.id, {
        "username": user.username,
        "first_name": user.first_name,
        "last_message": update.message.text,
        "messaged_at": datetime.now().isoformat()
    })
    
    # Notify admin of message
    await notify_admin(
        context,
        f"💬 New message from @{user.username or user.first_name}:\n\n{update.message.text}"
    )
    
    # Auto-responses based on keywords
    if any(word in message for word in ["price", "cost", "how much", "$"]):
        await pricing_command(update, context)
    
    elif any(word in message for word in ["restaurant", "menu", "cafe", "food"]):
        text = """
🍽️ Great choice for restaurants!

I recommend *Teal Pulse* ($12-18) for casual spots or *Holographic Mosaic* ($20-25) for upscale dining.

Want to see samples?
"""
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🌊 Teal Pulse", callback_data="style_teal_pulse")],
            [InlineKeyboardButton("🌈 Holographic", callback_data="style_holographic_mosaic")],
            [InlineKeyboardButton("🎨 All Styles", callback_data="view_styles")]
        ])
        await update.message.reply_text(text, parse_mode="Markdown", reply_markup=keyboard)
    
    elif any(word in message for word in ["scan", "work", "scannable"]):
        await update.message.reply_text(
            "✅ *98% First-Scan Success Rate*\n\nEvery QRON portal is tested to ensure it scans perfectly. If yours ever has issues, we remake it free!\n\nThe AI preserves QR data patterns while transforming the visual design.",
            parse_mode="Markdown"
        )
    
    elif any(word in message for word in ["hi", "hello", "hey", "start"]):
        await start(update, context)
    
    else:
        # Default response
        text = """
Thanks for your message! 🌌

I've forwarded it to our team and we'll get back to you soon.

In the meantime, feel free to explore:
"""
        await update.message.reply_text(
            text,
            reply_markup=get_main_menu_keyboard()
        )

# =============================================
# MAIN
# =============================================

def main():
    """Start the bot"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║           🌌 QRON - LIVING PORTALS TELEGRAM BOT 🌌           ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("❌ ERROR: Please set TELEGRAM_BOT_TOKEN in .env file")
        print("\nTo get a token:")
        print("1. Message @BotFather on Telegram")
        print("2. Send /newbot")
        print("3. Follow the prompts")
        print("4. Copy the token to .env")
        return
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("styles", styles_command))
    application.add_handler(CommandHandler("pricing", pricing_command))
    
    # Callback handler for buttons
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Message handler for free-form text
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, 
        handle_message
    ))
    
    # Start polling
    print(f"✅ Bot started!")
    print(f"🌐 Website: {WEBSITE_URL}")
    print(f"📊 Leads saved to: {leads_file}")
    print("\nPress Ctrl+C to stop\n")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

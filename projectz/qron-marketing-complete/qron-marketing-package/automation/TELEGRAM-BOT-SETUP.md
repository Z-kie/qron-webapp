# 🤖 QRON TELEGRAM SALES BOT
## Complete Setup Guide

---

## ⚠️ IMPORTANT: Token Security

I found a bot token from your previous conversations:
```
7644319309:AAHKksEdQN_owOzx3HAyt-aV0wl0vu5i8cU
```

**This token was previously exposed publicly and should have been revoked.**

### Option A: Use Existing Token (if not revoked)
If you didn't revoke it, you can try using it. But I recommend creating a new one.

### Option B: Create New Token (Recommended)
1. Open Telegram and message [@BotFather](https://t.me/BotFather)
2. Send: `/newbot`
3. Name: `QRON Living Portals`
4. Username: `@QRONPortalsBot` (or any available name)
5. Copy the new token

---

## 🚀 QUICK START (5 Minutes)

### Step 1: Install Dependencies
```bash
pip install python-telegram-bot python-dotenv aiohttp
```

### Step 2: Create .env File
```bash
cd qron-marketing-package/automation
cp .env.example .env
```

### Step 3: Edit .env with Your Token
```env
TELEGRAM_BOT_TOKEN=your_actual_token_here
ADMIN_CHAT_ID=your_telegram_user_id
WEBSITE_URL=https://qron.space
```

**To get your user ID:**
Message [@userinfobot](https://t.me/userinfobot) on Telegram

### Step 4: Add Sample Images
Copy your QR samples to:
```
automation/samples/
├── 01-neon-glitch.png
├── 02-holographic-mosaic.png
├── 03-matrix-cascade.png
├── 04-cosmic-nebula.png
├── 05-bioluminescent-deep.png
├── 06-prism-shift.png
├── 07-teal-pulse.png
└── 08-aurora-dreams.png
```

### Step 5: Run the Bot
```bash
python qron_telegram_bot.py
```

---

## 📱 BOT FEATURES

### Commands Users Can Send
| Command | Action |
|---------|--------|
| `/start` | Welcome message + main menu |
| `/styles` | View all 8 portal styles |
| `/pricing` | See pricing tiers |
| `/help` | Help & commands list |

### Interactive Buttons
- View All Styles
- Pricing breakdown
- Premium styles showcase
- Restaurant recommendations
- How it works
- Contact/support
- Direct website link

### Auto-Responses
The bot automatically responds to keywords:
- "price", "cost", "how much" → Shows pricing
- "restaurant", "menu", "cafe" → Restaurant recommendations
- "scan", "scannable" → Explains 98% scan rate
- "hello", "hi" → Welcome message

### Admin Notifications
You'll get Telegram notifications for:
- New users starting the bot
- Contact inquiries
- Order intentions
- Any user messages

### Lead Tracking
All interactions saved to `telegram_leads.json`:
```json
{
  "12345678": {
    "username": "customer",
    "first_name": "John",
    "started_at": "2024-01-01T12:00:00",
    "sample_requested": "cosmic_nebula",
    "order_intent": "cosmic_nebula"
  }
}
```

---

## 🔧 CONFIGURE BOT SETTINGS

### Set Bot Description (via BotFather)
```
/setdescription
@YourBot
🌌 QRON - Living Portals
Transform boring QR codes into stunning AI art
100% scannable • 8 styles • From $12
```

### Set Bot Commands (via BotFather)
```
/setcommands
@YourBot
start - Welcome & main menu
styles - View all 8 portal styles  
pricing - See pricing tiers
help - Get help
```

### Set Bot Profile Photo
Upload one of your portal images as the bot's profile picture!

---

## 🖥️ RUN 24/7 (Optional)

### Option A: Run on Your Computer
```bash
# Windows - Create run.bat
@echo off
cd C:\path\to\qron-marketing-package\automation
python qron_telegram_bot.py
pause
```

### Option B: Run on VPS (Linux)
```bash
# Install screen
sudo apt install screen

# Start in background
screen -S qron-bot
python qron_telegram_bot.py
# Press Ctrl+A, D to detach

# Reattach later
screen -r qron-bot
```

### Option C: Run on Railway/Render (Free)
1. Push code to GitHub
2. Connect to Railway.app or Render.com
3. Set environment variables
4. Deploy!

---

## 📊 MARKETING WITH THE BOT

### Share Your Bot Link
```
https://t.me/YourBotUsername
```

### Add to Social Bios
```
📱 Chat with us: t.me/QRONPortalsBot
```

### Twitter CTA
```
Want to see samples? Chat with our bot:
t.me/QRONPortalsBot 🤖
```

### Instagram Bio
```
💬 Instant samples: t.me/QRONPortalsBot
```

---

## 🎯 BOT SALES FLOW

```
User finds bot → /start
         ↓
   Views styles → Requests sample
         ↓
   Sees sample → Clicks "Order"
         ↓
   Goes to qron.space → Pays
         ↓
   You get notified → Deliver QR
```

---

## ❓ TROUBLESHOOTING

### Bot not responding?
1. Check token is correct in .env
2. Make sure bot is running (`python qron_telegram_bot.py`)
3. Try messaging /start

### Images not sending?
1. Make sure `samples/` folder exists
2. Check file names match exactly
3. Images should be PNG format

### Not getting admin notifications?
1. Get your user ID from @userinfobot
2. Add to ADMIN_CHAT_ID in .env
3. Restart bot

---

## 🔗 NEXT STEPS

1. ✅ Set up bot with your token
2. ✅ Add sample images
3. ✅ Test all commands
4. ✅ Share bot link on social media
5. ✅ Add to website as "Chat with us"
6. ✅ Monitor leads in telegram_leads.json

**Your Telegram sales bot is ready to convert leads 24/7!** 🤖🌌

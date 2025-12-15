# 🌌 QRON Telegram Web App

Complete Telegram Mini App for QRON Living Portals.

## 📦 Package Contents

```
qron-webapp/
├── index.html              ← The Web App (deploy this!)
├── qron_telegram_bot_v3.py ← Bot with Web App integration
├── RUN_WEBAPP_BOT.bat      ← One-click launcher
├── samples/                ← Your 8 portal images
│   ├── 01-neon-glitch.png
│   ├── 02-holographic-mosaic.png
│   └── ... (all 8 styles)
└── README.md               ← This file
```

---

## 🚀 DEPLOYMENT OPTIONS

### Option 1: GitHub Pages (FREE - Recommended)

1. **Create GitHub Repository**
   ```bash
   # Create new repo called "qron-webapp"
   # Go to github.com/new
   ```

2. **Upload Files**
   - Upload `index.html` and `samples/` folder to the repo

3. **Enable GitHub Pages**
   - Go to repo Settings → Pages
   - Source: Deploy from branch
   - Branch: main, / (root)
   - Save

4. **Get Your URL**
   ```
   https://YOUR_USERNAME.github.io/qron-webapp/
   ```

5. **Update Bot**
   - Open `qron_telegram_bot_v3.py`
   - Change `WEBAPP_URL` to your GitHub Pages URL
   - Set `SERVE_LOCAL_WEBAPP = False`

---

### Option 2: Vercel (FREE - Easiest)

1. **Go to [vercel.com](https://vercel.com)**

2. **Import GitHub Repo** or drag & drop files

3. **Deploy** - Click deploy, done!

4. **Get Your URL**
   ```
   https://qron-webapp.vercel.app
   ```

5. **Update Bot** with the Vercel URL

---

### Option 3: Cloudflare Pages (FREE)

1. **Go to [pages.cloudflare.com](https://pages.cloudflare.com)**

2. **Create Project** → Upload assets

3. **Upload** `index.html` and `samples/` folder

4. **Deploy**

5. **Get Your URL**
   ```
   https://qron-webapp.pages.dev
   ```

---

### Option 4: Netlify (FREE)

1. **Go to [netlify.com](https://netlify.com)**

2. **Drag & drop** your folder

3. **Get Your URL**
   ```
   https://qron-webapp.netlify.app
   ```

---

## 🔧 BOT CONFIGURATION

After deploying the Web App, update the bot:

```python
# In qron_telegram_bot_v3.py

WEBAPP_URL = "https://your-deployed-url.vercel.app"  # Your URL here!
SERVE_LOCAL_WEBAPP = False  # Disable local server
```

---

## 🧪 LOCAL TESTING

For testing before deployment:

1. **Install ngrok** (tunneling tool)
   ```bash
   # Download from ngrok.com
   # Or: brew install ngrok (Mac)
   # Or: choco install ngrok (Windows)
   ```

2. **Start Local Server**
   ```bash
   cd qron-webapp
   python -m http.server 8080
   ```

3. **Start ngrok Tunnel**
   ```bash
   ngrok http 8080
   ```

4. **Get HTTPS URL**
   ```
   https://abc123.ngrok.io  ← Use this in the bot
   ```

5. **Update Bot & Test**
   ```python
   WEBAPP_URL = "https://abc123.ngrok.io"
   ```

---

## 📱 WEBAPP FEATURES

### For Users
- **Interactive Gallery** - Browse all 8 styles
- **Filter by Tier** - Core, Signature, Premium tabs
- **Promo Codes** - Apply discounts in-app
- **Price Updates** - See discounted prices in real-time
- **Sample Images** - View high-quality previews
- **Order Flow** - Seamless checkout process

### User Interface
- **Dark Theme** - Matches Telegram's dark mode
- **Haptic Feedback** - Native feel on mobile
- **Swipe Gestures** - Close modals naturally
- **Responsive** - Works on all screen sizes

### Data Integration
- Orders sent back to bot automatically
- Promo codes validated in real-time
- User tracking for analytics

---

## 🎨 CUSTOMIZATION

### Change Colors
Edit CSS variables in `index.html`:
```css
:root {
    --primary: #7c3aed;    /* Main purple */
    --cyan: #06b6d4;       /* Accent cyan */
    --pink: #ec4899;       /* Accent pink */
    --emerald: #10b981;    /* Success/price green */
}
```

### Add/Remove Styles
Edit the `portals` object in JavaScript:
```javascript
const portals = {
    your_new_style: {
        name: "New Style",
        emoji: "🆕",
        description: "Description here",
        price: 20,
        tier: "signature",
        bestFor: ["Use Case 1", "Use Case 2"],
        image: "samples/new-style.png"
    }
};
```

### Change Promo Codes
Edit the `promoCodes` object:
```javascript
const promoCodes = {
    "NEWCODE": { discount: 25, type: "percent" },
    "FLAT10": { discount: 10, type: "fixed" }
};
```

---

## 📊 BOT COMMANDS

### User Commands
| Command | Action |
|---------|--------|
| `/start` | Welcome + menu |
| `/webapp` or `/app` | Open gallery |
| `/styles` | Quick style list |
| `/promo CODE` | Apply promo |

### Admin Commands
| Command | Action |
|---------|--------|
| `/admin` | Admin menu |
| `/stats` | Analytics |
| `/orders` | Recent orders |
| `/broadcast MSG` | Message all users |

---

## 🔒 SECURITY NOTES

1. **HTTPS Required** - Telegram Web Apps only work over HTTPS
2. **Token Safety** - Never expose your bot token publicly
3. **Validate Data** - The bot validates Web App data server-side

---

## 🆘 TROUBLESHOOTING

### "Web App not loading"
- Make sure URL is HTTPS
- Check if images are accessible
- Verify CORS headers are set

### "Images not showing"
- Upload `samples/` folder with your deployment
- Check image paths in JavaScript

### "Orders not received"
- Verify bot is running
- Check `webapp_data_handler` in bot code

### "Promo codes not working"
- Verify code exists in `promoCodes` object
- Check spelling (case-insensitive)

---

## 🚀 QUICK START CHECKLIST

1. [ ] Deploy `index.html` + `samples/` to hosting
2. [ ] Get your HTTPS URL
3. [ ] Update `WEBAPP_URL` in bot script
4. [ ] Set `SERVE_LOCAL_WEBAPP = False`
5. [ ] Run the bot
6. [ ] Test with `/webapp` command
7. [ ] Share your bot! 🎉

---

## 📱 SHARE YOUR BOT

Once everything is running:

```
https://t.me/YOUR_BOT_USERNAME
```

Add to:
- Your website
- Social media bios
- Email signatures
- Marketing materials

---

Made with 🌌 for QRON Living Portals

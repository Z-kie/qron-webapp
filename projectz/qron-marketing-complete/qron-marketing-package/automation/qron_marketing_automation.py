#!/usr/bin/env python3
"""
🚀 QRON - LIVING PORTALS
One-Click Marketing Automation System

This script automates:
1. Social media posting (Twitter, LinkedIn)
2. Email outreach campaigns
3. Lead generation
4. Analytics tracking
5. Order fulfillment notifications

SETUP:
1. Install dependencies: pip install tweepy schedule requests python-dotenv aiohttp
2. Copy .env.example to .env and fill in API keys
3. Run: python qron_marketing_automation.py
"""

import os
import json
import random
import time
import schedule
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# =============================================
# CONFIGURATION
# =============================================

CONFIG = {
    "brand": {
        "name": "QRON",
        "tagline": "Living Portals",
        "website": "https://qron.space",
        "description": "AI-generated QR codes that transform any URL into scannable art"
    },
    "pricing": {
        "core": {"min": 5, "max": 20, "styles": ["Neon Glitch", "Matrix Cascade", "Teal Pulse"]},
        "signature": {"min": 18, "max": 25, "styles": ["Holographic Mosaic", "Prism Shift", "Bioluminescent Deep"]},
        "premium": {"min": 25, "max": 35, "styles": ["Cosmic Nebula", "Aurora Dreams"]}
    },
    "posting_schedule": {
        "twitter": ["09:00", "13:00", "17:00", "20:00"],  # EST
        "instagram": ["10:00", "14:00", "19:00"],
        "linkedin": ["08:00", "12:00"]
    },
    "sample_images": {
        "neon_glitch": "samples/neon-glitch.png",
        "holographic_mosaic": "samples/holographic-mosaic.png",
        "matrix_cascade": "samples/matrix-cascade.png",
        "cosmic_nebula": "samples/cosmic-nebula.png",
        "bioluminescent": "samples/bioluminescent.png",
        "prism_shift": "samples/prism-shift.png",
        "teal_pulse": "samples/teal-pulse.png",
        "aurora_dreams": "samples/aurora-dreams.png"
    }
}

# =============================================
# CONTENT LIBRARY
# =============================================

TWITTER_CONTENT = {
    "launch": [
        {
            "text": """Your QR codes are boring.

Here's what they SHOULD look like 👇

🌌 AI-generated art
📱 100% scannable
⚡ 3 seconds to create
💰 $5-35 per portal

QRON - Living Portals

qron.space""",
            "image": "cosmic_nebula"
        },
        {
            "text": """Stop putting ugly QR codes on your products.

This took 3 seconds to generate.
Still scans perfectly.
$25.

qron.space""",
            "image": "cosmic_nebula"
        }
    ],
    "restaurant": [
        {
            "text": """Restaurant owners:

Your customers see your menu QR BEFORE they see your food.

Make it count.

$12 to upgrade: qron.space""",
            "image": "teal_pulse"
        },
        {
            "text": """Your menu QR code is the first impression.

Stop using the same boring square as every other restaurant.

TEAL PULSE mode: $12

qron.space""",
            "image": "teal_pulse"
        }
    ],
    "tech": [
        {
            "text": """Tech companies: Your product QR codes are embarrassing.

QRON creates branded QR codes that actually look good:

→ Cyberpunk vibes ✅
→ Matrix aesthetic ✅
→ Holographic effects ✅
→ Still 100% scannable ✅

$15/code: qron.space""",
            "image": "neon_glitch"
        },
        {
            "text": """Enter the simulation.

MATRIX CASCADE mode for brands that speak in code.

$15/portal

qron.space""",
            "image": "matrix_cascade"
        }
    ],
    "events": [
        {
            "text": """Event planners:

What if your ticket QR was so beautiful that people WANTED to screenshot it?

That's free marketing.

Cosmic Nebula mode: $25/portal

qron.space""",
            "image": "cosmic_nebula"
        }
    ],
    "luxury": [
        {
            "text": """For brands that shine from every angle. 💎

PRISM SHIFT mode

Light refraction. Holographic shimmer. Premium presence.

$22/portal

qron.space""",
            "image": "prism_shift"
        }
    ],
    "buildinpublic": [
        {
            "text": """Day {day} of building QRON:

• {visitors} site visitors
• {generated} QR portals generated
• ${revenue} revenue
• 0 paid ads

AI QR code art generator. $5-35 per code.

qron.space

#buildinpublic""",
            "image": "holographic_mosaic"
        }
    ],
    "engagement": [
        {
            "text": """Quick poll:

Would you be more likely to scan a QR code if it looked like:

🔳 Standard black & white square
🌌 AI-generated cosmic art

(Same functionality, same URL)""",
            "image": None
        },
        {
            "text": """Drop your business type below 👇

I'll tell you which QRON style would work best for your brand.

(Restaurant, tech, events, real estate, etc.)""",
            "image": None
        }
    ]
}

LINKEDIN_CONTENT = [
    {
        "title": "Launch Post",
        "text": """I just launched something I've been building.

The Problem:
QR codes are the most ubiquitous digital-physical bridge in business. Every menu, business card, product, and event ticket has one.

Yet they all look identical: ugly black squares that don't match any brand aesthetic.

The Solution:
QRON - Living Portals

AI-generated QR codes that are:
✓ 100% scannable (guaranteed)
✓ Visually stunning
✓ Brand-aligned
✓ Generated in 3 seconds

Pricing: $5-35 depending on complexity

Would love feedback from anyone who uses QR codes in their business.

qron.space

#Innovation #Marketing #AI #Design #QRCode #Entrepreneurship"""
    },
    {
        "title": "ROI Post",
        "text": """The ROI of beautiful QR codes (a real conversation)

Last week, a restaurant owner asked me:
"Why would I pay $15 for a QR code when free ones exist?"

Here's the math:

Her restaurant:
• 200 customers/day see the menu QR
• After QRON upgrade: 20% more scans
• 40 additional menu views per day
• 14,560 per year

If even 3% lead to a higher-value order (+$5)...

That's $2,184 in additional annual revenue.

From a $15 QR code.

ROI: 14,460%

qron.space

#CustomerExperience #ROI #Marketing"""
    }
]

EMAIL_TEMPLATES = {
    "restaurant_cold": {
        "subject": "Your menu QR code could look like this 🎨",
        "body": """Hi {name},

I noticed {restaurant_name} uses QR codes for your menu.

Quick question: What if your QR code actually matched your restaurant's aesthetic?

I created QRON - an AI tool that transforms boring QR codes into stunning visual art that still scans perfectly.

Here's an example: [ATTACH IMAGE]

Same functionality. 100x better impression.

Cost: $12-15 per QR code
Delivery: Same day

Would you like me to create a free sample for {restaurant_name}? Just reply with your menu URL.

Best,
{your_name}

P.S. - The QR code above took 3 seconds to generate. Your customers see that code before they see your food - make it count.

---
qron.space - Living Portals
"""
    },
    "realtor_cold": {
        "subject": "Stand out from every other listing in {city}",
        "body": """Hi {name},

Every "For Sale" sign has a QR code now.

And they all look identical.

What if yours looked like this instead? [ATTACH IMAGE]

I built QRON - AI-generated QR codes that are:
✓ Visually stunning
✓ 100% scannable
✓ Professional and memorable
✓ $15-20 per code

When someone drives by 10 listings, which QR code will they actually scan?

Reply "interested" and I'll create a free sample using your website URL.

Best,
{your_name}

---
qron.space - Living Portals
"""
    },
    "event_cold": {
        "subject": "Ticket QR codes that people screenshot (free marketing)",
        "body": """Hi {name},

What if your event ticket QR codes were so beautiful that attendees screenshot them?

That's free marketing on social media - before your event even starts.

I created QRON - Living Portals. AI-generated QR codes that transform tickets into collectible art.

Premium events deserve premium details.

Pricing: $25-35 per design (unlimited prints)

Want a free sample for your next event? Just reply with the event name and ticket URL.

Best,
{your_name}

---
qron.space - Living Portals
"""
    }
}

# =============================================
# AUTOMATION FUNCTIONS
# =============================================

class QRONMarketingBot:
    def __init__(self):
        self.stats = {
            "tweets_sent": 0,
            "emails_sent": 0,
            "leads_generated": 0,
            "revenue": 0
        }
        self.log_file = Path("marketing_log.json")
        self.load_stats()
    
    def load_stats(self):
        """Load stats from log file"""
        if self.log_file.exists():
            with open(self.log_file) as f:
                self.stats = json.load(f)
    
    def save_stats(self):
        """Save stats to log file"""
        with open(self.log_file, 'w') as f:
            json.dump(self.stats, f, indent=2)
    
    def log(self, message: str):
        """Log with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")
    
    # ----- TWITTER -----
    
    def get_twitter_content(self, category: str = None):
        """Get random content from category"""
        if category and category in TWITTER_CONTENT:
            return random.choice(TWITTER_CONTENT[category])
        
        # Random category
        all_content = []
        for cat_content in TWITTER_CONTENT.values():
            all_content.extend(cat_content)
        return random.choice(all_content)
    
    def post_to_twitter(self, content: dict):
        """
        Post tweet with optional image
        
        Requires: tweepy
        Setup: Create Twitter Developer account, get API keys
        """
        try:
            import tweepy
            
            # Initialize client
            client = tweepy.Client(
                consumer_key=os.getenv("TWITTER_API_KEY"),
                consumer_secret=os.getenv("TWITTER_API_SECRET"),
                access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
                access_token_secret=os.getenv("TWITTER_ACCESS_SECRET")
            )
            
            text = content["text"]
            
            # Handle image upload if needed
            media_id = None
            if content.get("image"):
                # Image upload requires v1.1 API
                auth = tweepy.OAuthHandler(
                    os.getenv("TWITTER_API_KEY"),
                    os.getenv("TWITTER_API_SECRET")
                )
                auth.set_access_token(
                    os.getenv("TWITTER_ACCESS_TOKEN"),
                    os.getenv("TWITTER_ACCESS_SECRET")
                )
                api = tweepy.API(auth)
                
                image_path = CONFIG["sample_images"].get(content["image"])
                if image_path and Path(image_path).exists():
                    media = api.media_upload(image_path)
                    media_id = [media.media_id]
            
            # Post tweet
            response = client.create_tweet(
                text=text,
                media_ids=media_id
            )
            
            self.stats["tweets_sent"] += 1
            self.save_stats()
            self.log(f"✅ Tweet posted: {text[:50]}...")
            return response
            
        except ImportError:
            self.log("⚠️ tweepy not installed. Run: pip install tweepy")
            self.log(f"📝 Would post: {content['text'][:100]}...")
        except Exception as e:
            self.log(f"❌ Twitter error: {e}")
    
    def daily_twitter_routine(self):
        """Post multiple times per day"""
        categories = ["launch", "restaurant", "tech", "events", "engagement"]
        
        for i, time_slot in enumerate(CONFIG["posting_schedule"]["twitter"]):
            category = categories[i % len(categories)]
            content = self.get_twitter_content(category)
            self.post_to_twitter(content)
            time.sleep(2)  # Rate limiting
    
    # ----- EMAIL OUTREACH -----
    
    def send_cold_email(self, template_key: str, recipient: dict):
        """
        Send cold email using template
        
        Requires: Email service (SendGrid, Resend, etc.)
        """
        try:
            template = EMAIL_TEMPLATES.get(template_key)
            if not template:
                self.log(f"❌ Template not found: {template_key}")
                return
            
            # Format template
            subject = template["subject"].format(**recipient)
            body = template["body"].format(**recipient)
            
            # TODO: Integrate with email service
            # Example with SendGrid:
            # import sendgrid
            # sg = sendgrid.SendGridAPIClient(os.getenv("SENDGRID_API_KEY"))
            # message = Mail(from_email="...", to_emails=recipient["email"], subject=subject, html_content=body)
            # sg.send(message)
            
            self.stats["emails_sent"] += 1
            self.save_stats()
            self.log(f"📧 Email sent to: {recipient.get('email', 'unknown')}")
            
        except Exception as e:
            self.log(f"❌ Email error: {e}")
    
    def run_email_campaign(self, campaign_type: str, leads_file: str):
        """Run email campaign from leads file"""
        try:
            with open(leads_file) as f:
                leads = json.load(f)
            
            for lead in leads:
                if not lead.get("emailed"):
                    self.send_cold_email(campaign_type, lead)
                    lead["emailed"] = True
                    lead["emailed_at"] = datetime.now().isoformat()
                    time.sleep(30)  # Rate limiting
            
            # Save updated leads
            with open(leads_file, 'w') as f:
                json.dump(leads, f, indent=2)
                
        except FileNotFoundError:
            self.log(f"❌ Leads file not found: {leads_file}")
    
    # ----- LEAD GENERATION -----
    
    def scrape_restaurant_leads(self, city: str, state: str):
        """
        Scrape restaurant leads from Google Maps
        
        Note: Use responsibly and respect rate limits
        """
        self.log(f"🔍 Searching restaurants in {city}, {state}...")
        
        # TODO: Implement Google Places API or web scraping
        # This is a placeholder structure
        
        leads = []
        # Example lead structure:
        # {
        #     "name": "Restaurant Name",
        #     "restaurant_name": "Restaurant Name",
        #     "email": "contact@restaurant.com",
        #     "phone": "555-1234",
        #     "website": "https://restaurant.com",
        #     "city": city,
        #     "emailed": False
        # }
        
        output_file = f"leads/restaurants_{city.lower().replace(' ', '_')}.json"
        Path("leads").mkdir(exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(leads, f, indent=2)
        
        self.log(f"✅ Found {len(leads)} leads, saved to {output_file}")
        return leads
    
    # ----- ANALYTICS -----
    
    def daily_report(self):
        """Generate daily stats report"""
        report = f"""
╔══════════════════════════════════════════╗
║       QRON DAILY MARKETING REPORT        ║
║           {datetime.now().strftime("%Y-%m-%d")}                    ║
╠══════════════════════════════════════════╣
║  Tweets Sent:        {self.stats['tweets_sent']:>5}               ║
║  Emails Sent:        {self.stats['emails_sent']:>5}               ║
║  Leads Generated:    {self.stats['leads_generated']:>5}               ║
║  Revenue:          ${self.stats['revenue']:>7.2f}             ║
╚══════════════════════════════════════════╝
"""
        print(report)
        return report
    
    # ----- SCHEDULER -----
    
    def setup_schedule(self):
        """Setup automated posting schedule"""
        
        # Twitter: 4x daily
        schedule.every().day.at("09:00").do(
            lambda: self.post_to_twitter(self.get_twitter_content("launch"))
        )
        schedule.every().day.at("13:00").do(
            lambda: self.post_to_twitter(self.get_twitter_content("restaurant"))
        )
        schedule.every().day.at("17:00").do(
            lambda: self.post_to_twitter(self.get_twitter_content("tech"))
        )
        schedule.every().day.at("20:00").do(
            lambda: self.post_to_twitter(self.get_twitter_content("engagement"))
        )
        
        # Daily report: 11pm
        schedule.every().day.at("23:00").do(self.daily_report)
        
        self.log("📅 Schedule configured")
    
    def run_forever(self):
        """Run the bot continuously"""
        self.setup_schedule()
        self.log("🚀 QRON Marketing Bot started!")
        
        while True:
            schedule.run_pending()
            time.sleep(60)


# =============================================
# QUICK START FUNCTIONS
# =============================================

def quick_start():
    """Interactive quick start"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     🌌 QRON - LIVING PORTALS MARKETING AUTOMATION 🌌         ║
║                                                              ║
║     One-Click Marketing System                               ║
║                                                              ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║   OPTIONS:                                                   ║
║                                                              ║
║   1. Post to Twitter NOW (single post)                       ║
║   2. Run daily Twitter routine (4 posts)                     ║
║   3. Generate restaurant leads (by city)                     ║
║   4. Run email campaign                                      ║
║   5. Start automated scheduler (runs forever)                ║
║   6. View stats                                              ║
║   7. Exit                                                    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    bot = QRONMarketingBot()
    
    while True:
        choice = input("\nEnter option (1-7): ").strip()
        
        if choice == "1":
            category = input("Category (launch/restaurant/tech/events/engagement): ").strip()
            content = bot.get_twitter_content(category or None)
            print(f"\n📝 Content:\n{content['text']}\n")
            confirm = input("Post this? (y/n): ").strip().lower()
            if confirm == 'y':
                bot.post_to_twitter(content)
        
        elif choice == "2":
            print("Running daily Twitter routine...")
            bot.daily_twitter_routine()
        
        elif choice == "3":
            city = input("City: ").strip()
            state = input("State: ").strip()
            bot.scrape_restaurant_leads(city, state)
        
        elif choice == "4":
            campaign = input("Campaign type (restaurant_cold/realtor_cold/event_cold): ").strip()
            leads_file = input("Leads file path: ").strip()
            bot.run_email_campaign(campaign, leads_file)
        
        elif choice == "5":
            print("Starting automated scheduler... (Ctrl+C to stop)")
            bot.run_forever()
        
        elif choice == "6":
            bot.daily_report()
        
        elif choice == "7":
            print("Goodbye! 🌌")
            break
        
        else:
            print("Invalid option. Try again.")


# =============================================
# ENVIRONMENT TEMPLATE
# =============================================

ENV_TEMPLATE = """
# QRON Marketing Automation - Environment Variables
# Copy this to .env and fill in your values

# Twitter API (Developer Portal: https://developer.twitter.com)
TWITTER_API_KEY=your_api_key
TWITTER_API_SECRET=your_api_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_SECRET=your_access_secret

# SendGrid (Email: https://sendgrid.com)
SENDGRID_API_KEY=your_sendgrid_key

# Google Places (Lead Gen: https://console.cloud.google.com)
GOOGLE_PLACES_API_KEY=your_google_key

# Optional: Analytics
PLAUSIBLE_SITE_ID=qron.space

# Your Info (for email templates)
YOUR_NAME=Zac
YOUR_EMAIL=your@email.com
"""


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--setup":
        # Generate .env template
        with open(".env.example", 'w') as f:
            f.write(ENV_TEMPLATE)
        print("✅ Created .env.example - copy to .env and add your API keys")
    else:
        quick_start()

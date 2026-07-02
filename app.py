"""
OGAds Content Locker Web — app.py
Professional landing pages with OGAds CPA content locker integration.
Multiple niches: Gaming, Crypto, Gift Cards, Software, etc.
"""

import os
import sqlite3
import hashlib
import string
import random
import tempfile
from datetime import datetime, timedelta
from functools import wraps
from flask import (
    Flask, request, redirect, render_template, jsonify,
    session, url_for, g, abort, send_from_directory
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "ogads-locker-pro-secret-key-change-me")

# Use /tmp for Vercel serverless (read-only filesystem except /tmp)
if os.environ.get("VERCEL"):
    app.config["DATABASE"] = os.path.join(tempfile.gettempdir(), "ogads.db")
else:
    app.config["DATABASE"] = os.environ.get("DATABASE", "ogads.db")

# ─── OGAds Settings (GANTI DENGAN PUNYA LO) ───
OGADS_CONTENT_LOCKER_ID = os.environ.get("OGADS_LOCKER_ID", "YOUR_LOCKER_ID")
OGADS_API_KEY = os.environ.get("OGADS_API_KEY", "YOUR_API_KEY")
OGADS_SUB_ID = os.environ.get("OGADS_SUB_ID", "main")

# ─── Niche Templates ───
NICHES = {
    "gaming": {
        "name": "Gaming Rewards",
        "emoji": "🎮",
        "color": "#8b5cf6",
        "gradient": "from-violet-600 to-purple-900",
        "bg": "linear-gradient(135deg, #1a1033 0%, #0f0a2e 50%, #1a0a3e 100%)",
        "offers": [
            {"title": "Free V-Bucks Generator", "desc": "Get up to 13,500 V-Bucks instantly", "icon": "💎", "platform": "Fortnite"},
            {"title": "Free Robux", "desc": "Claim 10,000 Robux for your account", "icon": "🪙", "platform": "Roblox"},
            {"title": "Free UC PUBG Mobile", "desc": "Get 8,100 UC without spending", "icon": "🎯", "platform": "PUBG"},
            {"title": "Free COD Points", "desc": "Unlock 10,000 CP instantly", "icon": "🔫", "platform": "Call of Duty"},
            {"title": "Free FIFA Coins", "desc": "Get 1,000,000 coins for Ultimate Team", "icon": "⚽", "platform": "FIFA"},
            {"title": "Free Diamond Mobile Legends", "desc": "Claim 5,000 Diamonds now", "icon": "💠", "platform": "MLBB"},
        ]
    },
    "giftcards": {
        "name": "Gift Card Rewards",
        "emoji": "🎁",
        "color": "#22c55e",
        "gradient": "from-green-600 to-emerald-900",
        "bg": "linear-gradient(135deg, #0a1a0f 0%, #0d2818 50%, #0a2012 100%)",
        "offers": [
            {"title": "Free $100 Google Play Gift Card", "desc": "Redeem instantly to your account", "icon": "🎮", "platform": "Google Play"},
            {"title": "Free $50 Amazon Gift Card", "desc": "Shop anything on Amazon", "icon": "📦", "platform": "Amazon"},
            {"title": "Free $100 iTunes Gift Card", "desc": "Use for apps, music & more", "icon": "🎵", "platform": "Apple"},
            {"title": "Free $50 Steam Wallet", "desc": "Buy any game on Steam", "icon": "🎮", "platform": "Steam"},
            {"title": "Free $25 PayPal Cash", "desc": "Transfer to your bank account", "icon": "💵", "platform": "PayPal"},
            {"title": "Free $50 PlayStation Store", "desc": "Get PS5 games & DLCs", "icon": "🎮", "platform": "PlayStation"},
        ]
    },
    "crypto": {
        "name": "Crypto Airdrops",
        "emoji": "🪙",
        "color": "#f59e0b",
        "gradient": "from-amber-600 to-orange-900",
        "bg": "linear-gradient(135deg, #1a1505 0%, #2a1f0a 50%, #1a1205 100%)",
        "offers": [
            {"title": "Free $500 Bitcoin Airdrop", "desc": "Claim BTC directly to your wallet", "icon": "₿", "platform": "Bitcoin"},
            {"title": "Free Ethereum Airdrop", "desc": "Get 0.5 ETH for free", "icon": "⟠", "platform": "Ethereum"},
            {"title": "Free Solana Airdrop", "desc": "Claim 10 SOL instantly", "icon": "◎", "platform": "Solana"},
            {"title": "Free USDT Airdrop", "desc": "Get 200 USDT to your wallet", "icon": "💲", "platform": "Tether"},
            {"title": "Free BNB Airdrop", "desc": "Claim 2 BNB now", "icon": "🔶", "platform": "BNB Chain"},
            {"title": "Free XRP Airdrop", "desc": "Get 500 XRP for free", "icon": "✕", "platform": "Ripple"},
        ]
    },
    "software": {
        "name": "Premium Software",
        "emoji": "💻",
        "color": "#3b82f6",
        "gradient": "from-blue-600 to-indigo-900",
        "bg": "linear-gradient(135deg, #0a0f1a 0%, #0d1528 50%, #0a1225 100%)",
        "offers": [
            {"title": "Free Netflix Premium", "desc": "1 year subscription unlocked", "icon": "🎬", "platform": "Netflix"},
            {"title": "Free Spotify Premium", "desc": "No ads, unlimited skips", "icon": "🎵", "platform": "Spotify"},
            {"title": "Free Adobe Creative Cloud", "desc": "Full access to all apps", "icon": "🎨", "platform": "Adobe"},
            {"title": "Free NordVPN Premium", "desc": "3 year subscription", "icon": "🔒", "platform": "NordVPN"},
            {"title": "Free Canva Pro", "desc": "All premium templates & features", "icon": "✨", "platform": "Canva"},
            {"title": "Free ChatGPT Plus", "desc": "GPT-4 access for 6 months", "icon": "🤖", "platform": "OpenAI"},
        ]
    },
    "mobile": {
        "name": "Mobile Rewards",
        "emoji": "📱",
        "color": "#ec4899",
        "gradient": "from-pink-600 to-rose-900",
        "bg": "linear-gradient(135deg, #1a0a15 0%, #2a0f1f 50%, #1a0a18 100%)",
        "offers": [
            {"title": "Free iPhone 16 Pro", "desc": "Complete offers to claim", "icon": "📱", "platform": "Apple"},
            {"title": "Free Samsung Galaxy S25", "desc": "Latest flagship phone", "icon": "📱", "platform": "Samsung"},
            {"title": "Free AirPods Pro 3", "desc": "Brand new, sealed box", "icon": "🎧", "platform": "Apple"},
            {"title": "Free $500 Cash App", "desc": "Direct transfer to your account", "icon": "💰", "platform": "Cash App"},
            {"title": "Free Temu Gift Box", "desc": "Shop free on Temu", "icon": "📦", "platform": "Temu"},
            {"title": "Free Shein Gift Card", "desc": "$200 shopping credit", "icon": "👗", "platform": "Shein"},
        ]
    },
}


# ─── Database ───────────────────────────────────────────────

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db:
        db.close()

def init_db():
    db = sqlite3.connect(app.config["DATABASE"])
    db.executescript("""
        CREATE TABLE IF NOT EXISTS pages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            slug TEXT UNIQUE NOT NULL,
            niche TEXT NOT NULL,
            title TEXT NOT NULL,
            custom_headline TEXT DEFAULT '',
            locker_id TEXT DEFAULT '',
            is_active INTEGER DEFAULT 1,
            total_views INTEGER DEFAULT 0,
            total_clicks INTEGER DEFAULT 0,
            total_conversions INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            page_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            ip_address TEXT,
            user_agent TEXT,
            country TEXT DEFAULT 'unknown',
            sub_id TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (page_id) REFERENCES pages(id)
        );

        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_events_page ON events(page_id);
        CREATE INDEX IF NOT EXISTS idx_events_date ON events(created_at);
    """)
    # Create default admin
    pw = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        db.execute("INSERT OR IGNORE INTO admin (username, password_hash) VALUES (?, ?)", ("admin", pw))
    except:
        pass
    db.commit()
    db.close()

def generate_slug(length=8):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "admin_id" not in session:
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated


# ─── Public Routes ──────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", niches=NICHES)

@app.route("/p/<slug>")
def view_page(slug):
    db = get_db()
    page = db.execute("SELECT * FROM pages WHERE slug = ? AND is_active = 1", (slug,)).fetchone()
    if not page:
        abort(404)

    niche = NICHES.get(page["niche"], NICHES["gaming"])
    locker_id = page["locker_id"] or OGADS_CONTENT_LOCKER_ID

    # Track view
    db.execute("INSERT INTO events (page_id, event_type, ip_address, user_agent, country, sub_id) VALUES (?, 'view', ?, ?, ?, ?)",
        (page["id"], request.remote_addr, request.headers.get("User-Agent", "")[:255],
         request.headers.get("CF-IPCountry", "unknown"), request.args.get("s1", OGADS_SUB_ID)))
    db.execute("UPDATE pages SET total_views = total_views + 1 WHERE id = ?", (page["id"],))
    db.commit()

    return render_template("locker_page.html",
        page=page, niche=niche, locker_id=locker_id, offers=niche["offers"])

@app.route("/b/<slug>")
def view_blogspot_page(slug):
    db = get_db()
    page = db.execute("SELECT * FROM pages WHERE slug = ? AND is_active = 1", (slug,)).fetchone()
    if not page:
        abort(404)

    niche = NICHES.get(page["niche"], NICHES["gaming"])
    locker_id = page["locker_id"] or OGADS_CONTENT_LOCKER_ID

    # Track view
    db.execute("INSERT INTO events (page_id, event_type, ip_address, user_agent, country, sub_id) VALUES (?, 'view', ?, ?, ?, ?)",
        (page["id"], request.remote_addr, request.headers.get("User-Agent", "")[:255],
         request.headers.get("CF-IPCountry", "unknown"), request.args.get("s1", OGADS_SUB_ID)))
    db.execute("UPDATE pages SET total_views = total_views + 1 WHERE id = ?", (page["id"],))
    db.commit()

    return render_template("blogspot_style.html",
        page=page, niche=niche, locker_id=locker_id)

@app.route("/click/<slug>")
def track_click(slug):
    db = get_db()
    page = db.execute("SELECT * FROM pages WHERE slug = ?", (slug,)).fetchone()
    if page:
        db.execute("INSERT INTO events (page_id, event_type, ip_address, user_agent, sub_id) VALUES (?, 'click', ?, ?, ?)",
            (page["id"], request.remote_addr, request.headers.get("User-Agent", "")[:255], request.args.get("s1", "")))
        db.execute("UPDATE pages SET total_clicks = total_clicks + 1 WHERE id = ?", (page["id"],))
        db.commit()
    return jsonify({"ok": True})

@app.route("/convert/<slug>")
def track_conversion(slug):
    db = get_db()
    page = db.execute("SELECT * FROM pages WHERE slug = ?", (slug,)).fetchone()
    if page:
        db.execute("INSERT INTO events (page_id, event_type, ip_address, user_agent, sub_id) VALUES (?, 'conversion', ?, ?, ?)",
            (page["id"], request.remote_addr, request.headers.get("User-Agent", "")[:255], request.args.get("s1", "")))
        db.execute("UPDATE pages SET total_conversions = total_conversions + 1 WHERE id = ?", (page["id"],))
        db.commit()
    return jsonify({"ok": True})


# ─── Admin Routes ───────────────────────────────────────────

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        pw_hash = hashlib.sha256(password.encode()).hexdigest()
        db = get_db()
        admin = db.execute("SELECT * FROM admin WHERE username = ? AND password_hash = ?", (username, pw_hash)).fetchone()
        if admin:
            session["admin_id"] = admin["id"]
            return redirect(url_for("admin_dashboard"))
        return render_template("admin_login.html", error="Login gagal")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_id", None)
    return redirect(url_for("admin_login"))

@app.route("/admin")
@admin_required
def admin_dashboard():
    db = get_db()
    pages = db.execute("SELECT * FROM pages ORDER BY created_at DESC").fetchall()

    # Stats
    total_views = sum(p["total_views"] for p in pages) if pages else 0
    total_clicks = sum(p["total_clicks"] for p in pages) if pages else 0
    total_conversions = sum(p["total_conversions"] for p in pages) if pages else 0
    cvr = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0

    # Last 7 days chart
    chart_labels = []
    chart_views = []
    chart_conversions = []
    for i in range(6, -1, -1):
        day = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        chart_labels.append((datetime.now() - timedelta(days=i)).strftime("%b %d"))
        v = db.execute("SELECT COUNT(*) FROM events WHERE event_type='view' AND DATE(created_at)=?", (day,)).fetchone()[0]
        c = db.execute("SELECT COUNT(*) FROM events WHERE event_type='conversion' AND DATE(created_at)=?", (day,)).fetchone()[0]
        chart_views.append(v)
        chart_conversions.append(c)

    return render_template("admin_dashboard.html",
        pages=pages, total_views=total_views, total_clicks=total_clicks,
        total_conversions=total_conversions, cvr=cvr,
        chart_labels=chart_labels, chart_views=chart_views, chart_conversions=chart_conversions,
        niches=NICHES, ogads_locker_id=OGADS_CONTENT_LOCKER_ID)

@app.route("/admin/create", methods=["POST"])
@admin_required
def admin_create_page():
    slug = request.form.get("custom_slug", "").strip() or generate_slug()
    niche = request.form.get("niche", "gaming")
    title = request.form.get("title", "").strip()
    custom_headline = request.form.get("custom_headline", "").strip()
    locker_id = request.form.get("locker_id", "").strip()

    if niche not in NICHES:
        return jsonify({"error": "Niche tidak valid"}), 400

    db = get_db()
    existing = db.execute("SELECT id FROM pages WHERE slug = ?", (slug,)).fetchone()
    if existing:
        return jsonify({"error": "Slug sudah dipakai"}), 400

    db.execute("INSERT INTO pages (slug, niche, title, custom_headline, locker_id) VALUES (?, ?, ?, ?, ?)",
        (slug, niche, title or NICHES[niche]["name"], custom_headline, locker_id))
    db.commit()
    return jsonify({"ok": True, "slug": slug, "url": f"{request.host_url}p/{slug}"})

@app.route("/admin/page/<int:page_id>/toggle", methods=["POST"])
@admin_required
def admin_toggle_page(page_id):
    db = get_db()
    page = db.execute("SELECT * FROM pages WHERE id = ?", (page_id,)).fetchone()
    if not page:
        return jsonify({"error": "Not found"}), 404
    new_status = 0 if page["is_active"] else 1
    db.execute("UPDATE pages SET is_active = ? WHERE id = ?", (new_status, page_id))
    db.commit()
    return jsonify({"active": bool(new_status)})

@app.route("/admin/page/<int:page_id>/delete", methods=["POST"])
@admin_required
def admin_delete_page(page_id):
    db = get_db()
    db.execute("DELETE FROM events WHERE page_id = ?", (page_id,))
    db.execute("DELETE FROM pages WHERE id = ?", (page_id,))
    db.commit()
    return jsonify({"ok": True})

@app.route("/admin/page/<int:page_id>/stats")
@admin_required
def admin_page_stats(page_id):
    db = get_db()
    page = db.execute("SELECT * FROM pages WHERE id = ?", (page_id,)).fetchone()
    if not page:
        return jsonify({"error": "Not found"}), 404

    daily = db.execute("""
        SELECT DATE(created_at) as date, event_type, COUNT(*) as count
        FROM events WHERE page_id = ? AND created_at >= DATE('now', '-30 days')
        GROUP BY DATE(created_at), event_type ORDER BY date DESC
    """, (page_id,)).fetchall()

    countries = db.execute("""
        SELECT country, COUNT(*) as count FROM events
        WHERE page_id = ? AND event_type = 'view'
        GROUP BY country ORDER BY count DESC LIMIT 10
    """, (page_id,)).fetchall()

    subs = db.execute("""
        SELECT sub_id, event_type, COUNT(*) as count FROM events
        WHERE page_id = ? GROUP BY sub_id, event_type ORDER BY count DESC
    """, (page_id,)).fetchall()

    return jsonify({
        "page": dict(page),
        "daily": [dict(d) for d in daily],
        "countries": [dict(c) for c in countries],
        "subs": [dict(s) for s in subs]
    })


# ─── Static ─────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


# Initialize DB on import (for Vercel serverless)
init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=True)

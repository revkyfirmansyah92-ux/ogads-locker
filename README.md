# 🎯 OGAds Content Locker

Professional CPA content locker web app with OGAds integration. Built with Flask + SQLite + Tailwind CSS.

## Features

- 🎨 5 Niche templates (Gaming, Gift Cards, Crypto, Software, Mobile)
- 🔒 OGAds Content Locker integration
- 📊 Admin dashboard with real-time analytics
- 🎯 Custom slug + headline per page
- 🔗 Sub ID tracking (`?s1=` parameter)
- ⏱️ Countdown timer + urgency elements
- 🎉 Confetti animations + social proof
- 📱 Responsive design (mobile-friendly)
- ⚡ Blogspot-style & Premium-style layouts

## Quick Start

```bash
# Install
pip install flask

# Run
python app.py

# Access
# Homepage: http://localhost:5001
# Admin: http://localhost:5001/admin (admin / admin123)
```

## Deploy to Vercel

1. Push to GitHub
2. Connect repo to Vercel
3. Set environment variables:
   - `OGADS_LOCKER_ID` — your OGAds locker ID
   - `SECRET_KEY` — random secret key

## Create Pages

```bash
# Via admin dashboard (recommended)
# Go to http://your-domain/admin

# Via API
curl -X POST http://localhost:5001/admin/create \
  -d "niche=gaming&title=Free+V-Bucks&custom_slug=vbucks" \
  -b cookies.txt
```

## Page Types

| Route | Style | Description |
|---|---|---|
| `/p/<slug>` | Premium | Professional dark theme with animations |
| `/b/<slug>` | Blogspot | Minimal style like blogspot reward pages |

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `OGADS_LOCKER_ID` | `YOUR_LOCKER_ID` | OGAds content locker ID |
| `OGADS_API_KEY` | `YOUR_API_KEY` | OGAds API key |
| `SECRET_KEY` | auto-generated | Flask secret key |
| `PORT` | `5001` | Server port |

## License

MIT

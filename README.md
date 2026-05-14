# Tour251 API 🗺️

A modern, scalable Django REST API for tourist attractions with AI integration, real-time weather, and modular architecture.

## Features

- **Modular Architecture**: Separate apps for attractions, accommodations, transport, weather, AI services, and user management
- **Dual Environment**: SQLite + local storage (dev) / PostgreSQL + Cloudinary (production)
- **AI Integration**: Dynamic provider switching (OpenAI, Gemini, xAI) via environment config
- **Real-time Weather**: Live weather data with intelligent caching and logging
- **Geographic Search**: Nearby attractions and accommodations with distance calculations
- **Role-based Access**: Admin, Manager, Editor, Viewer roles with configurable permissions
- **Production Ready**: Rate limiting, request logging, security headers, Sentry integration
- **Modern Admin**: Customizable admin dashboard with settings management

## Quick Start

### Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements/development.txt

# Copy environment file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

### Production

```bash
pip install -r requirements/production.txt

# Set environment
export DJANGO_SETTINGS_MODULE=config.settings.production

# Run with gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```

## API Endpoints

### Attractions
- `GET /api/v1/attractions/` - List with metadata (city, location, hero image, transport)
- `GET /api/v1/attractions/featured/` - Featured attractions
- `GET /api/v1/attractions/search/?q=query` - Search across all fields
- `GET /api/v1/attractions/<slug>/` - Detail with weather, nearby, accommodations
- `GET /api/v1/attractions/categories/` - All categories
- `GET /api/v1/attractions/cities/` - All cities

### Accommodations
- `GET /api/v1/accommodations/` - List accommodations
- `GET /api/v1/accommodations/<slug>/` - Accommodation detail

### Transport
- `GET /api/v1/transport/` - List transport providers
- `GET /api/v1/transport/<slug>/` - Provider detail

### Weather
- `GET /api/v1/weather/current/?lat=xx&lon=xx` - Current weather

### AI Services
- `POST /api/v1/ai/generate/` - Generate travel content (auth required)
- `POST /api/v1/ai/recommendations/` - AI attraction recommendations (auth required)
- `GET /api/v1/ai/providers/` - List available AI providers

### Admin
- `GET /api/v1/admin/settings/` - Admin settings (admin only)
- `GET /api/v1/admin/access-levels/` - Access levels (admin only)

### Authentication
- `POST /api/v1/auth/register/` - Register new user
- `POST /api/v1/auth/login/` - Login and get token
- `POST /api/v1/auth/logout/` - Logout
- `GET /api/v1/auth/profile/` - Get/update profile

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DJANGO_SECRET_KEY` | Django secret key | Yes |
| `DJANGO_DEBUG` | Debug mode (True/False) | Yes |
| `DATABASE_URL` | PostgreSQL connection string | Production |
| `REDIS_URL` | Redis connection string | Production |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name | Production |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key | Yes |
| `OPENAI_API_KEY` | OpenAI API key | Optional |
| `GEMINI_API_KEY` | Google Gemini API key | Optional |
| `XAI_API_KEY` | xAI API key | Optional |
| `DEFAULT_AI_PROVIDER` | Default AI provider | Optional |

## Architecture

```
Tour251_api/
├── apps/
│   ├── attractions/      # Attraction models, views, admin
│   ├── accommodations/   # Accommodation models, views
│   ├── transport/        # Transport provider models, views
│   ├── weather/          # Weather service with caching
│   ├── ai_services/      # Dynamic AI provider integration
│   ├── users/            # Custom user model with roles
│   ├── admin_config/     # Admin dashboard settings
│   └── core/             # Core utilities and health check
├── config/
│   ├── settings/         # Base, dev, production settings
│   ├── urls.py           # URL routing
│   ├── wsgi.py           # WSGI config
│   └── asgi.py           # ASGI config
├── middleware/           # Custom middleware (logging, rate limiting)
├── utils/                # Helper utilities (cache, geo, exceptions)
├── templates/            # Admin templates
├── static/               # Static files
├── logs/                 # Application logs
├── media/                # Uploaded media (dev)
├── requirements/         # Environment-specific dependencies
└── manage.py             # Django management
```

## License

MIT

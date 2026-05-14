# Tour251 API - Complete Project Summary

## 🏗️ Architecture Overview

### Modular App Structure
The project follows Django's app-based architecture with 8 distinct modules:

| App | Purpose | Models | Key Features |
|-----|---------|--------|-------------|
| **core** | Foundation | None | Health check, admin branding |
| **users** | Authentication | User (custom) | Role-based access, token auth |
| **attractions** | Main content | Attraction, City, Category | Geo search, featured content |
| **accommodations** | Lodging | Accommodation | Proximity search |
| **transport** | Transport | TransportProvider | Multi-type providers |
| **weather** | Live data | None | OpenWeatherMap API, caching |
| **ai_services** | AI integration | None | Multi-provider (OpenAI/Gemini/xAI) |
| **admin_config** | Dashboard settings | AdminSettings, AccessLevel | Singleton config, role management |

## 🔌 API Endpoints

### 1. Attraction List with Metadata
```
GET /api/v1/attractions/
```
**Response:**
```json
{
  "count": 150,
  "next": "http://api.example.com/api/v1/attractions/?page=2",
  "results": [
    {
      "id": 1,
      "name": "Eiffel Tower",
      "slug": "eiffel-tower",
      "short_description": "Iconic iron lattice tower",
      "city": {"id": 1, "name": "Paris", "country": "France"},
      "categories": [{"id": 1, "name": "Landmark", "icon": "landmark"}],
      "hero_image_url": "https://res.cloudinary.com/.../eiffel.jpg",
      "rating": "4.80",
      "price_range": "$$",
      "duration_minutes": 180,
      "is_featured": true,
      "available_transport": [
        {"id": 1, "name": "Paris Metro", "type": "metro", "price_estimate": "€1.90"}
      ],
      "latitude": 48.8584,
      "longitude": 2.2945
    }
  ]
}
```

**Query Parameters:**
- `city` - Filter by city ID
- `category` - Filter by category ID
- `search` - Search by name/description
- `ordering` - Sort by rating, name, created_at
- `page_size` - Items per page (max 100)

### 2. Attraction Detail with Full Info
```
GET /api/v1/attractions/eiffel-tower/
```
**Response:**
```json
{
  "id": 1,
  "name": "Eiffel Tower",
  "slug": "eiffel-tower",
  "description": "The Eiffel Tower is a wrought-iron lattice tower...",
  "city": {"id": 1, "name": "Paris", "country": "France"},
  "location": "SRID=4326;POINT(2.2945 48.8584)",
  "latitude": 48.8584,
  "longitude": 2.2945,
  "address": "Champ de Mars, 5 Av. Anatole France",
  "hero_image_url": "https://res.cloudinary.com/.../eiffel.jpg",
  "gallery_urls": [...],
  "rating": "4.80",
  "review_count": 12543,
  "price_range": "$$",
  "opening_hours": {"monday": "09:00-23:45", ...},
  "duration_minutes": 180,
  "nearby_attractions": [
    {
      "id": 2,
      "name": "Louvre Museum",
      "distance_km": 3.2,
      ...
    }
  ],
  "nearby_accommodations": [
    {
      "id": 1,
      "name": "Hotel Pullman",
      "type": "hotel",
      "rating": "4.50",
      "price_per_night": "250.00",
      "distance_km": 0.8
    }
  ],
  "weather": {
    "temperature": 18.5,
    "feels_like": 17.2,
    "humidity": 65,
    "description": "scattered clouds",
    "main": "Clouds",
    "icon": "03d",
    "wind_speed": 3.5,
    "timestamp": "2026-05-05T14:30:00",
    "cached": false
  },
  "available_transport": [
    {
      "id": 1,
      "name": "Paris Metro",
      "type": "metro",
      "description": "Efficient subway system",
      "contact_info": "+33 1 40 46 46 46",
      "price_estimate": "€1.90",
      "rating": "4.20",
      "booking_url": "https://ratp.fr"
    }
  ]
}
```

**Caching & Logging:**
- Weather data cached for 10 minutes (configurable in Admin Settings)
- Nearby attractions cached for 1 hour
- All weather fetches logged to `logs/weather.log`
- Cache hits/misses logged with coordinates

### 3. Featured Attractions
```
GET /api/v1/attractions/featured/
```
Returns attractions with `is_featured=True` and `status="featured"`, ordered by `featured_order`.

### 4. Search
```
GET /api/v1/attractions/search/?q=louvre&lat=48.8566&lon=2.3522
```
**Features:**
- Full-text search across name, description, city, categories, address
- Optional proximity sorting when lat/lon provided
- Distance annotation for geo-sorted results

## 🤖 AI Integration

### Dynamic Provider Switching
The `AIProviderFactory` automatically selects available providers:

```python
# Usage in views
provider = AIProviderFactory.get_provider("openai")  # Specific
provider = AIProviderFactory.get_provider()  # Default from settings
```

**Fallback Chain:**
1. Requested provider → 2. Default provider → 3. Any available provider

### Supported Providers
| Provider | Model | Environment Key |
|----------|-------|----------------|
| OpenAI | gpt-4o-mini | `OPENAI_API_KEY` |
| Google Gemini | gemini-pro | `GEMINI_API_KEY` |
| xAI (Grok) | grok-beta | `XAI_API_KEY` |

### Endpoints
```
POST /api/v1/ai/generate/
Body: {"prompt": "Best time to visit Paris?", "provider": "openai"}

POST /api/v1/ai/recommendations/
Body: {"city": "Paris", "interests": ["art", "history"], "budget": "medium"}

GET /api/v1/ai/providers/
Response: {"available_providers": ["openai", "gemini"], "default_provider": "openai"}
```

## 👥 User Management & Roles

### Role Hierarchy
| Role | Permissions |
|------|------------|
| **Admin** | Full access, user management, settings |
| **Manager** | Content management, view analytics |
| **Editor** | Create/edit attractions, accommodations |
| **Viewer** | Read-only access to all public endpoints |

### Authentication
- Token-based authentication via DRF
- Session authentication for admin
- Registration/login endpoints
- Profile management

## ⚙️ Admin Dashboard Configuration

### AdminSettings (Singleton Model)
Accessible at `/admin/admin_config/adminsettings/1/change/`:

| Setting | Default | Description |
|---------|---------|-------------|
| `nearby_distance_km` | 10.0 | Max distance for nearby attractions |
| `nearby_max_results` | 5 | Max nearby attractions shown |
| `weather_cache_minutes` | 10 | Weather cache duration |
| `default_ai_provider` | openai | Default AI provider |
| `api_rate_limit_per_minute` | 100 | Anonymous rate limit |
| `authenticated_rate_limit` | 1000 | Authenticated rate limit |
| `max_featured_attractions` | 10 | Max featured items |
| `maintenance_mode` | False | Read-only mode |

### AccessLevel Model
Configure role permissions dynamically:
- `can_manage_attractions`
- `can_manage_users`
- `can_manage_settings`
- `can_view_analytics`

## 🛡️ Middleware & Security

### RequestLoggingMiddleware
- Logs all requests with timing (duration_ms)
- Adds `X-Request-ID` header to responses
- Separate log files for different concerns
- JSON formatting for production parsing

### RateLimitMiddleware
- General rate limiting: 200/minute for non-API
- DRF throttling: 100/day anonymous, 1000/day authenticated
- Configurable via admin settings

### Security Headers (Production)
- `SECURE_SSL_REDIRECT`
- `SECURE_HSTS_SECONDS = 31536000`
- `SESSION_COOKIE_SECURE`
- `CSRF_COOKIE_SECURE`
- `X_FRAME_OPTIONS = DENY`

## 🗄️ Database Configuration

### Development (SQLite)
```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
```

### Production (PostgreSQL + PostGIS)
```python
DATABASES = {
    "default": env.db("DATABASE_URL")
}
DATABASES["default"]["ENGINE"] = "django.contrib.gis.db.backends.postgis"
```

**Required PostgreSQL Extensions:**
- `postgis` - Geographic objects
- `postgis_topology` - Topology support

## ☁️ Storage Configuration

### Development (Local)
```python
DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"
MEDIA_ROOT = BASE_DIR / "media"
```

### Production (Cloudinary)
```python
DEFAULT_FILE_STORAGE = "cloudinary_storage.storage.MediaCloudinaryStorage"
CLOUDINARY_STORAGE = {
    "CLOUD_NAME": env("CLOUDINARY_CLOUD_NAME"),
    "API_KEY": env("CLOUDINARY_API_KEY"),
    "API_SECRET": env("CLOUDINARY_API_SECRET"),
}
```

## 📊 Caching Strategy

### Development (Dummy Cache)
```python
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.dummy.DummyCache",
    }
}
```

### Production (Redis)
```python
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env("REDIS_URL"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    }
}
```

**Cache Keys:**
- `weather:{lat}:{lon}` - Weather data (10 min TTL)
- `nearby_attractions:{attraction_id}` - Nearby results (1 hour TTL)

## 🚀 Deployment

### Development
```bash
python manage.py runserver
# or
python manage.py runserver 0.0.0.0:8000
```

### Production (Gunicorn)
```bash
gunicorn config.wsgi:application     --bind 0.0.0.0:8000     --workers 4     --worker-class sync     --access-logfile logs/access.log     --error-logfile logs/error.log
```

### Docker (Example)
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements/production.txt .
RUN pip install -r production.txt
COPY . .
RUN python manage.py collectstatic --noinput
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## 📝 Environment Variables

```bash
# Core
DJANGO_SETTINGS_MODULE=config.settings.development
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True

# Database (Production)
DATABASE_URL=postgres://user:pass@localhost:5432/Tour251

# Cache (Production)
REDIS_URL=redis://localhost:6379/0

# Storage (Production)
CLOUDINARY_CLOUD_NAME=your-cloud
CLOUDINARY_API_KEY=your-key
CLOUDINARY_API_SECRET=your-secret

# AI Services
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=...
XAI_API_KEY=...
DEFAULT_AI_PROVIDER=openai

# Weather
OPENWEATHER_API_KEY=...

# Security
ALLOWED_HOSTS=localhost,api.example.com
CORS_ALLOWED_ORIGINS=http://localhost:3000

# Monitoring (Optional)
SENTRY_DSN=https://...
```

## 🧪 Testing

```bash
# Install test dependencies
pip install -r requirements/development.txt

# Run tests
pytest

# With coverage
pytest --cov=apps --cov-report=html
```

## 📈 Monitoring

### Logs
- `logs/api.log` - General API logs (JSON format)
- `logs/weather.log` - Weather service logs
- `logs/access.log` - Gunicorn access logs
- `logs/error.log` - Gunicorn error logs

### Sentry Integration
Configure `SENTRY_DSN` for automatic error tracking with performance monitoring.

## 🔧 Maintenance Commands

```bash
# Create superuser
python manage.py createsuperuser

# Update admin settings
python manage.py shell -c "from apps.admin_config.models import AdminSettings; s=AdminSettings.get_settings(); s.nearby_distance_km=15; s.save()"

# Clear weather cache
python manage.py shell -c "from django.core.cache import cache; cache.clear()"

# Backup database
python manage.py dumpdata > backup.json

# Load fixtures
python manage.py loaddata fixtures/initial_data.json
```

---

**Built with Django 5.1 + Django REST Framework 3.15**

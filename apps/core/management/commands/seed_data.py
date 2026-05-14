"""
Seed data command for Ethiopian Orthodox Tourist Attractions and Addis Ababa.
Focuses on religious tourism with rich cultural, historical, and practical data.

NB. AI Generated

Usage:
    python manage.py seed_data
    python manage.py seed_data --clear  # Clear existing data first
"""
import json
import uuid
import random
from decimal import Decimal
from datetime import datetime, timedelta, date
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.contenttypes.models import ContentType
from django.contrib.auth import get_user_model

from apps.accommodations.models import Accommodation
from apps.attractions.models import Attraction, Category, City
from apps.transport.models import TransportProvider

User = get_user_model()

# Ethiopian Orthodox Church Attractions Data
ATTRACTIONS = [
    {
        "name": "Holy Trinity Cathedral (Kidist Selassie)",
        "city": "Addis Ababa",
        "category": ["religious", "historical"],
        "latitude": 9.0301,
        "longitude": 38.7650,
        "address": "Arat Kilo, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/holy_trinity_cathedral.jpg",
        "gallery": [
            "attractions/gallery/holy_trinity_1.jpg",
            "attractions/gallery/holy_trinity_2.jpg",
            "attractions/gallery/holy_trinity_3.jpg",
        ],
        "rating": 4.80,
        "review_count": 245,
        "price_range": "$$",
        "description": "The Holy Trinity Cathedral, known in Amharic as Kidist Selassie, is the highest-ranking Ethiopian Orthodox Tewahedo cathedral in Addis Ababa. Built to commemorate Ethiopia's liberation from Italian occupation, it serves as the final resting place of Emperor Haile Selassie I and Empress Menen Asfaw. The cathedral features stunning stained glass windows, intricate murals depicting biblical scenes with Ethiopian motifs, and a magnificent dome. The adjacent museum houses an impressive collection of religious artifacts, imperial thrones, and ecclesiastical vestments. This living monument represents the heart of Ethiopian Orthodox Christianity in the capital.",
        "short_description": "Ethiopia's highest-ranking Orthodox cathedral, final resting place of Emperor Haile Selassie I, featuring stunning architecture and a museum of religious treasures.",
        "opening_hours": {
            "monday": "08:00-18:00",
            "tuesday": "08:00-18:00",
            "wednesday": "08:00-18:00",
            "thursday": "08:00-18:00",
            "friday": "08:00-18:00",
            "saturday": "08:00-18:00",
            "sunday": "06:00-13:00, 14:00-18:00"
        },
        "duration_minutes": 120,
        "best_time_to_visit": "Early morning or late afternoon. Sunday mornings offer the most authentic worship experience with traditional chanting and drumming. Major Orthodox festivals like Timkat (Epiphany) and Meskel (Finding of the True Cross) are spectacular.",
        "peak_hours": ["09:00-11:00", "14:00-16:00"],
        "is_featured": True,
        "featured_order": 1,
        "status": "featured",
        "safety_health": {
            "safety_rating": "low",
            "safety_description": "Very safe area during daylight hours. Well-patrolled by security. Be mindful of pickpockets in crowded areas during festivals.",
            "emergency_contacts": {
                "police": "991",
                "ambulance": "997",
                "fire": "939"
            },
            "nearest_hospital": "Tikur Anbessa Specialized Hospital (2.5 km)",
            "nearest_police": "Arat Kilo Police Station (0.3 km)",
            "altitude_meters": 2355,
            "wheelchair_accessible": True,
        },
        "culture_etiquette": {
            "cultural_significance": "Most important Orthodox cathedral in Ethiopia. Houses imperial tombs and significant religious relics.",
            "historical_background": "Built in 1942 to commemorate Ethiopian victory against Italian occupation. Emperor Haile Selassie personally oversaw construction.",
            "local_customs": [
                "Remove shoes before entering the inner sanctuary",
                "Women should cover their hair with a scarf (available at entrance)",
                "Men and women sit separately during services",
                "Stand when clergy enter or during Gospel reading"
            ],
            "dress_code": "Modest attire required. Shoulders and knees must be covered. White clothing preferred for worship.",
            "dress_code_strictness": "religious",
            "photography_allowed": True,
            "photography_restrictions": "No flash photography inside the cathedral. Photography during services requires permission. No photos of the Holy of Holies.",
            "language_tips": [
                {"amharic": "Selam", "english": "Peace/Greetings"},
                {"amharic": "Ameseginalehu", "english": "Thank you"},
                {"amharic": "Egziabher yimesgen", "english": "God bless you"}
            ],
            "tipping_custom": "Guides appreciate tips of 100-200 Birr for a thorough tour.",
            "religious_sensitivity": "This is an active place of worship. Maintain silence during prayers. Do not interrupt services."
        },
        "health_guide": {
            "nearest_hospital": "Tikur Anbessa Specialized Hospital",
            "hospital_distance_km": 2.5,
            "nearest_pharmacy": "Arat Kilo Pharmacy (0.2 km)",
            "altitude_sickness_risk": True,
            "altitude_warning": "Addis Ababa sits at 2,355m. Take it easy first day. Stay hydrated.",
            "sun_protection_needed": True,
            "travel_insurance_recommended": True,
        },
        "entry_requirements": {
            "has_entry_fee": True,
            "adult_price": 200.00,
            "student_price": 100.00,
            "currency": "ETB",
            "advance_booking_required": False,
            "guided_tour_available": True,
            "children_allowed": True,
            "id_required": False,
        }
    },
    {
        "name": "St. George's Cathedral (Giorgis)",
        "city": "Addis Ababa",
        "category": ["religious", "historical", "cultural"],
        "latitude": 9.0367,
        "longitude": 38.7520,
        "address": "Piazza, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/st_george_cathedral.jpg",
        "gallery": [
            "attractions/gallery/st_george_1.jpg",
            "attractions/gallery/st_george_2.jpg",
        ],
        "rating": 4.70,
        "review_count": 189,
        "price_range": "$",
        "description": "St. George's Cathedral is one of Addis Ababa's most iconic landmarks, known for its distinctive octagonal shape and beautiful neo-classical architecture. Built in 1896 by Emperor Menelik II to commemorate Ethiopia's victory over Italy at the Battle of Adwa, it houses the finest examples of traditional Ethiopian Orthodox church art. The cathedral museum contains an extraordinary collection of religious manuscripts, crosses, crowns, and ceremonial robes dating back centuries. Emperor Haile Selassie was crowned here in 1930, making it a site of immense historical significance.",
        "short_description": "Iconic octagonal cathedral built by Emperor Menelik II, featuring remarkable Orthodox art and the site of Haile Selassie's coronation.",
        "opening_hours": {
            "monday": "08:00-12:00, 14:00-17:30",
            "tuesday": "08:00-12:00, 14:00-17:30",
            "wednesday": "08:00-12:00, 14:00-17:30",
            "thursday": "08:00-12:00, 14:00-17:30",
            "friday": "08:00-12:00, 14:00-17:30",
            "saturday": "08:00-12:00, 14:00-17:30",
            "sunday": "08:00-13:00"
        },
        "duration_minutes": 90,
        "best_time_to_visit": "Visit during morning hours for best light through the stained glass. The feast day of St. George (April 23) features spectacular processions.",
        "is_featured": True,
        "featured_order": 2,
        "status": "featured",
        "safety_health": {
            "safety_rating": "low",
            "nearest_hospital": "St. Paul's Hospital (3 km)",
            "altitude_meters": 2400,
        },
        "culture_etiquette": {
            "cultural_significance": "Site of Haile Selassie's 1930 coronation. Symbol of Ethiopian resistance and Orthodox faith.",
            "dress_code": "Modest dress required. White clothing preferred but not mandatory.",
            "dress_code_strictness": "religious",
            "photography_allowed": True,
            "sacred_sites_info": "The inner sanctuary (Mekdes) contains the Tabot, a consecrated altar slab representing the Ark of the Covenant.",
        },
        "health_guide": {
            "nearest_hospital": "St. Paul's Hospital",
            "hospital_distance_km": 3.0,
            "altitude_sickness_risk": True,
        },
        "entry_requirements": {
            "has_entry_fee": True,
            "adult_price": 150.00,
            "student_price": 75.00,
            "currency": "ETB",
            "children_allowed": True,
        }
    },
    {
        "name": "Medhane Alem Cathedral (Savior of the World)",
        "city": "Addis Ababa",
        "category": ["religious"],
        "latitude": 8.9997,
        "longitude": 38.7873,
        "address": "Bole Sub City, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/medhane_alem.jpg",
        "gallery": [
            "attractions/gallery/medhane_alem_1.jpg",
            "attractions/gallery/medhane_alem_2.jpg",
        ],
        "rating": 4.60,
        "review_count": 156,
        "price_range": "$",
        "description": "Medhane Alem Cathedral, meaning 'Savior of the World', is the second-largest Orthodox church in Africa. This massive cathedral, inaugurated in 2005, showcases modern Ethiopian Orthodox architecture while maintaining traditional elements. Its vast interior can accommodate over 15,000 worshippers. The church features elaborate murals depicting Ethiopian saints, biblical scenes, and the nine saints who brought Christianity to Ethiopia. The adjacent Sunday School complex, administrative offices, and beautiful gardens make it a complete religious center.",
        "short_description": "Africa's second-largest Orthodox cathedral with capacity for 15,000 worshippers, featuring spectacular modern religious architecture.",
        "opening_hours": {
            "monday": "07:00-18:00",
            "tuesday": "07:00-18:00",
            "wednesday": "07:00-18:00",
            "thursday": "07:00-18:00",
            "friday": "07:00-18:00",
            "saturday": "07:00-18:00",
            "sunday": "05:00-19:00"
        },
        "duration_minutes": 60,
        "best_time_to_visit": "Sunday morning services are vibrant with massive congregations. Christmas (Genna) celebrations here are breathtaking.",
        "is_featured": True,
        "featured_order": 3,
        "status": "featured",
        "entry_requirements": {
            "has_entry_fee": False,
            "currency": "ETB",
            "children_allowed": True,
        }
    },
    {
        "name": "Raguel Church (Entoto Kidane Mehret)",
        "city": "Addis Ababa",
        "category": ["religious", "historical"],
        "latitude": 9.1100,
        "longitude": 38.7740,
        "address": "Entoto Mountain, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/raguel_church.jpg",
        "gallery": [],
        "rating": 4.50,
        "review_count": 98,
        "price_range": "$",
        "description": "Perched on the historic Entoto Mountain, Raguel Church (also known as Entoto Kidane Mehret) offers a serene spiritual retreat with panoramic views of Addis Ababa. Built during the reign of Emperor Menelik II, this church holds deep historical significance as part of the original Entoto complex, the precursor to modern Addis Ababa. The church's traditional round architecture with intricate thatched roofing represents authentic Ethiopian Orthodox building techniques. The surrounding eucalyptus forest, planted during Menelik's era, creates a peaceful, contemplative atmosphere.",
        "short_description": "Historic mountain church with panoramic city views, representing traditional Ethiopian Orthodox architecture on sacred Entoto Mountain.",
        "opening_hours": {
            "monday": "08:00-17:00",
            "tuesday": "08:00-17:00",
            "wednesday": "08:00-17:00",
            "thursday": "08:00-17:00",
            "friday": "08:00-17:00",
            "saturday": "08:00-17:00",
            "sunday": "06:00-16:00"
        },
        "duration_minutes": 90,
        "best_time_to_visit": "Early morning for clear views of Addis. Combine with visit to Entoto Maryam Church and Menelik Palace.",
        "is_featured": False,
        "status": "active",
        "safety_health": {
            "altitude_meters": 3000,
            "altitude_sickness_risk": True,
            "altitude_warning": "At 3,000m altitude, take precautions. Walk slowly, stay hydrated.",
        },
        "culture_etiquette": {
            "dress_code": "Warm clothing recommended due to high altitude. Modest dress required for church entry.",
            "dress_code_strictness": "religious",
        }
    },
    {
        "name": "Entoto Maryam Church",
        "city": "Addis Ababa",
        "category": ["religious", "historical", "cultural"],
        "latitude": 9.1153,
        "longitude": 38.7718,
        "address": "Entoto Mountain, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/entoto_maryam.jpg",
        "gallery": [],
        "rating": 4.65,
        "review_count": 134,
        "price_range": "$",
        "description": "Entoto Maryam Church is one of the oldest and most historically significant churches in Addis Ababa, founded by Emperor Menelik II in 1876. Located atop Entoto Mountain, it served as the religious center when Entoto was Ethiopia's capital before the founding of Addis Ababa. The church houses precious religious artifacts, ancient manuscripts, and the original royal prayer chambers. The adjacent museum displays Menelik II's crown, royal garments, and historical photographs. The surrounding area includes the ruins of Menelik's original palace, offering a glimpse into Ethiopia's imperial past.",
        "short_description": "Historic church founded by Emperor Menelik II with museum displaying royal artifacts, located on sacred Entoto Mountain.",
        "opening_hours": {
            "monday": "09:00-17:00",
            "tuesday": "09:00-17:00",
            "wednesday": "09:00-17:00",
            "thursday": "09:00-17:00",
            "friday": "09:00-17:00",
            "saturday": "09:00-17:00",
            "sunday": "07:00-15:00"
        },
        "duration_minutes": 120,
        "best_time_to_visit": "Combine with Raguel Church visit. Morning offers best weather and clearest views.",
        "is_featured": True,
        "featured_order": 4,
        "status": "featured",
    },
    {
        "name": "Lalibela Rock-Hewn Churches",
        "city": "Lalibela",
        "category": ["religious", "historical", "cultural"],
        "latitude": 12.0317,
        "longitude": 39.0450,
        "address": "Lalibela, Amhara Region, Ethiopia",
        "hero_image": "attractions/hero/lalibela.jpg",
        "gallery": [],
        "rating": 4.95,
        "review_count": 567,
        "price_range": "$$$",
        "description": "The Rock-Hewn Churches of Lalibela represent one of the world's most extraordinary architectural and religious achievements. Carved entirely from solid rock in the 12th-13th centuries under King Lalibela's vision of creating a 'New Jerusalem', these eleven monolithic churches are interconnected by a labyrinth of tunnels and trenches. Each church is unique in design, with Bete Giorgis (St. George) being the most iconic, carved in the shape of a perfect cross. These living churches continue to serve as active places of worship, with ancient liturgies, chanting, and rituals practiced daily by devoted priests and pilgrims.",
        "short_description": "UNESCO World Heritage site featuring 11 magnificent monolithic churches carved from solid rock, known as the 'New Jerusalem'.",
        "opening_hours": {
            "monday": "08:00-17:30",
            "tuesday": "08:00-17:30",
            "wednesday": "08:00-17:30",
            "thursday": "08:00-17:30",
            "friday": "08:00-17:30",
            "saturday": "08:00-17:30",
            "sunday": "08:00-13:00"
        },
        "duration_minutes": 300,
        "best_time_to_visit": "September-October during Meskel celebrations. Ethiopian Christmas (Genna) on January 7 features thousands of pilgrims. Early morning for best photography.",
        "is_featured": True,
        "featured_order": 5,
        "status": "featured",
        "entry_requirements": {
            "has_entry_fee": True,
            "adult_price": 50.00,
            "student_price": 25.00,
            "currency": "USD",
            "advance_booking_required": False,
            "passport_required": True,
            "guided_tour_available": True,
        }
    },
    {
        "name": "Debre Libanos Monastery",
        "city": "Debre Libanos",
        "category": ["religious", "historical", "natural"],
        "latitude": 9.6927,
        "longitude": 38.8609,
        "address": "Debre Libanos, Oromia Region, Ethiopia",
        "hero_image": "attractions/hero/debre_libanos.jpg",
        "gallery": [],
        "rating": 4.75,
        "review_count": 203,
        "price_range": "$",
        "description": "Debre Libanos Monastery, founded in 1284 by Saint Tekle Haymanot, is one of Ethiopia's most important monastic centers. Dramatically situated on a terrace between a cliff and the Jemma River gorge, the monastery offers breathtaking natural beauty alongside profound spiritual significance. The modern church, built in 1961 after the original was destroyed, features stunning stained glass windows and intricate murals. The nearby 'Tekle Haymanot Cave' where the saint prayed for 29 years remains a powerful pilgrimage site. The Portuguese Bridge and endemic Gelada baboons add to the unique experience.",
        "short_description": "Ancient monastery founded by Saint Tekle Haymanot with dramatic canyon views, cave shrine, and endemic wildlife.",
        "opening_hours": {
            "monday": "06:00-18:00",
            "tuesday": "06:00-18:00",
            "wednesday": "06:00-18:00",
            "thursday": "06:00-18:00",
            "friday": "06:00-18:00",
            "saturday": "06:00-18:00",
            "sunday": "06:00-18:00"
        },
        "duration_minutes": 240,
        "best_time_to_visit": "October to February for pleasant hiking weather. The saint's feast day on December 13 attracts thousands.",
        "is_featured": False,
        "status": "active",
        "safety_health": {
            "altitude_meters": 2480,
            "nearest_hospital": "Fiche Hospital (50 km)",
        }
    },
    {
        "name": "National Museum of Ethiopia (Lucy)",
        "city": "Addis Ababa",
        "category": ["museum", "cultural", "historical"],
        "latitude": 9.0383,
        "longitude": 38.7618,
        "address": "King George VI Street, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/national_museum.jpg",
        "gallery": [],
        "rating": 4.50,
        "review_count": 312,
        "price_range": "$",
        "description": "The National Museum of Ethiopia is home to the world-famous Lucy (Dinkinesh), the 3.2-million-year-old Australopithecus afarensis fossil that revolutionized our understanding of human evolution. Beyond Lucy, the museum houses an extraordinary collection spanning Ethiopian history from prehistoric times through the Axumite Empire to modern Ethiopia. The ethnographic section displays traditional costumes, musical instruments, and artifacts from Ethiopia's diverse cultures. The art gallery features works by Ethiopia's most celebrated artists, including Afewerk Tekle's masterpieces.",
        "short_description": "Home to the 3.2-million-year-old Lucy fossil and comprehensive Ethiopian historical and cultural collections.",
        "opening_hours": {
            "monday": "08:30-17:30",
            "tuesday": "08:30-17:30",
            "wednesday": "08:30-17:30",
            "thursday": "08:30-17:30",
            "friday": "08:30-17:30",
            "saturday": "08:30-17:30",
            "sunday": "08:30-17:30"
        },
        "duration_minutes": 120,
        "is_featured": True,
        "featured_order": 6,
        "status": "featured",
        "entry_requirements": {
            "has_entry_fee": True,
            "adult_price": 10.00,
            "student_price": 5.00,
            "currency": "ETB",
        }
    },
    {
        "name": "Merkato Market",
        "city": "Addis Ababa",
        "category": ["shopping", "cultural"],
        "latitude": 9.0305,
        "longitude": 38.7389,
        "address": "Merkato, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/merkato.jpg",
        "gallery": [],
        "rating": 4.20,
        "review_count": 178,
        "price_range": "$",
        "description": "Merkato is Africa's largest open-air market and a sensory explosion of colors, sounds, and aromas. This sprawling commercial district covers several square kilometers and sells everything from aromatic Ethiopian coffee and colorful spices to traditional textiles, handcrafted jewelry, and electronics. The recycling section is particularly fascinating, where artisans transform scrap metal into cooking pots and utensils. Navigate through narrow alleys past mounds of berbere spice, frankincense, and myrrh. A guided tour is essential to fully appreciate this labyrinthine marketplace's hidden treasures.",
        "short_description": "Africa's largest open-air market offering an unforgettable sensory experience with spices, crafts, and local culture.",
        "opening_hours": {
            "monday": "07:00-19:00",
            "tuesday": "07:00-19:00",
            "wednesday": "07:00-19:00",
            "thursday": "07:00-19:00",
            "friday": "07:00-19:00",
            "saturday": "07:00-19:00",
            "sunday": "Closed"
        },
        "duration_minutes": 180,
        "best_time_to_visit": "Morning hours for best activity and cooler temperatures. Avoid Friday afternoons when it's most crowded.",
        "is_featured": False,
        "status": "active",
        "safety_health": {
            "safety_rating": "moderate",
            "safety_description": "Be vigilant against pickpocketing in crowded areas. Keep valuables secure. Use a local guide.",
        }
    },
    {
        "name": "Unity Park",
        "city": "Addis Ababa",
        "category": ["cultural", "park", "historical"],
        "latitude": 9.0200,
        "longitude": 38.7630,
        "address": "Grand Palace, Addis Ababa, Ethiopia",
        "hero_image": "attractions/hero/unity_park.jpg",
        "gallery": [],
        "rating": 4.55,
        "review_count": 145,
        "price_range": "$$",
        "description": "Unity Park, opened in 2019 within the grounds of the historic Grand Palace, offers visitors unprecedented access to Ethiopia's imperial heritage. The park features beautifully restored palace buildings, indigenous gardens showcasing Ethiopia's diverse flora, a zoo with endemic species, and cultural pavilions representing Ethiopia's regions. The highlight is the tour of the palace's state rooms, where emperors received dignitaries and governed. The park symbolizes Ethiopia's motto of 'Unity in Diversity' and provides stunning photo opportunities throughout.",
        "short_description": "Historic palace complex transformed into a cultural park showcasing Ethiopia's imperial heritage and regional diversity.",
        "opening_hours": {
            "tuesday": "09:00-16:00",
            "wednesday": "09:00-16:00",
            "thursday": "09:00-16:00",
            "friday": "09:00-16:00",
            "saturday": "09:00-16:00",
            "sunday": "09:00-16:00"
        },
        "duration_minutes": 180,
        "is_featured": False,
        "status": "active",
        "entry_requirements": {
            "has_entry_fee": True,
            "adult_price": 200.00,
            "student_price": 100.00,
            "currency": "ETB",
            "advance_booking_required": True,
        }
    },
]

# Accommodations Data
ACCOMMODATIONS = [
    {
        "name": "Sheraton Addis, a Luxury Collection Hotel",
        "accommodation_type": "hotel",
        "description": "The Sheraton Addis is Ethiopia's premier luxury hotel, set in beautifully landscaped gardens with panoramic city views. This palatial property offers world-class amenities including multiple restaurants, a heated swimming pool, spa, and elegant rooms blending European luxury with Ethiopian artistry. Located near the National Palace and major attractions, it provides an oasis of sophistication in the heart of Addis Ababa.",
        "latitude": 9.0163,
        "longitude": 38.7638,
        "address": "Taitu Street, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.70,
        "review_count": 289,
        "price_per_night": 350.00,
        "currency": "USD",
        "amenities": ["Pool", "Spa", "Fitness Center", "5 Restaurants", "Business Center", "Airport Shuttle", "Free WiFi", "Parking"],
        "phone": "+251 11 517 1717",
        "email": "reservations.addis@sheraton.com",
        "website": "https://www.marriott.com/hotels/travel/addsi-sheraton-addis/",
        "is_active": True,
    },
    {
        "name": "Hyatt Regency Addis Ababa",
        "accommodation_type": "hotel",
        "description": "The Hyatt Regency Addis Ababa is a modern luxury hotel conveniently located near Bole International Airport. Featuring contemporary African design, spacious rooms with floor-to-ceiling windows, and exceptional dining options including the popular Oriental Kitchen, it caters to both business and leisure travelers. The hotel's central location provides easy access to major attractions and shopping areas.",
        "latitude": 8.9945,
        "longitude": 38.7850,
        "address": "Meskel Square, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.50,
        "review_count": 198,
        "price_per_night": 250.00,
        "currency": "USD",
        "amenities": ["Pool", "Fitness Center", "3 Restaurants", "Spa", "Business Center", "Free WiFi", "Parking"],
        "phone": "+251 11 517 1234",
        "is_active": True,
    },
    {
        "name": "Golden Tulip Addis Ababa",
        "accommodation_type": "hotel",
        "description": "Golden Tulip Addis Ababa offers comfortable mid-range accommodation with excellent service and modern amenities. Located in the Bole district near restaurants, cafes, and shopping, it provides great value for travelers wanting convenience and comfort. The rooftop restaurant offers stunning city views and serves both international and Ethiopian cuisine.",
        "latitude": 9.0010,
        "longitude": 38.7855,
        "address": "Bole Road, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.20,
        "review_count": 156,
        "price_per_night": 120.00,
        "currency": "USD",
        "amenities": ["Restaurant", "Bar", "Fitness Center", "Free WiFi", "Airport Shuttle", "Business Center"],
        "phone": "+251 11 618 0100",
        "is_active": True,
    },
    {
        "name": "Caravan Hotel Addis",
        "accommodation_type": "hotel",
        "description": "Caravan Hotel offers comfortable, affordable accommodation in a convenient location. Popular with budget-conscious travelers and tour groups, it provides clean rooms, friendly service, and a restaurant serving delicious Ethiopian and continental cuisine. The rooftop terrace offers panoramic views of the surrounding mountains.",
        "latitude": 9.0130,
        "longitude": 38.7420,
        "address": "Mickey Leland Street, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.00,
        "review_count": 89,
        "price_per_night": 60.00,
        "currency": "USD",
        "amenities": ["Restaurant", "Free WiFi", "Airport Shuttle", "Bar", "Terrace"],
        "phone": "+251 11 551 2323",
        "is_active": True,
    },
    {
        "name": "Mad Vervet Backpackers Hostel",
        "accommodation_type": "hostel",
        "description": "Mad Vervet Backpackers Hostel is Addis Ababa's premier budget accommodation, popular with international backpackers and young travelers. Located in a quiet neighborhood, it offers dormitory beds and private rooms, a communal kitchen, garden area, and regular social events. The friendly staff organize cultural activities and city tours, making it easy to meet fellow travelers.",
        "latitude": 9.0150,
        "longitude": 38.7800,
        "address": "Bole Sub City, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.10,
        "review_count": 67,
        "price_per_night": 15.00,
        "currency": "USD",
        "amenities": ["Communal Kitchen", "Garden", "Free WiFi", "Laundry", "Luggage Storage", "Tour Desk"],
        "phone": "+251 91 234 5678",
        "is_active": True,
    },
    {
        "name": "Ethiopian Skylight Hotel",
        "accommodation_type": "hotel",
        "description": "Ethiopian Skylight Hotel, owned by Ethiopian Airlines, offers world-class accommodation directly connected to Bole International Airport. Perfect for transit passengers and business travelers, it features luxurious rooms, multiple international restaurants, a stunning pool area, and the largest conference facilities in Ethiopia. The hotel's design incorporates Ethiopian cultural elements throughout.",
        "latitude": 8.9820,
        "longitude": 38.7960,
        "address": "Bole International Airport, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.45,
        "review_count": 234,
        "price_per_night": 200.00,
        "currency": "USD",
        "amenities": ["Pool", "Spa", "Fitness Center", "6 Restaurants", "Business Center", "Free Airport Shuttle", "Conference Center"],
        "phone": "+251 11 517 0000",
        "is_active": True,
    },
    {
        "name": "Hotel Lobelia",
        "accommodation_type": "bnb",
        "description": "Hotel Lobelia is a charming family-run guesthouse offering personalized Ethiopian hospitality in a peaceful residential area. The traditional Ethiopian coffee ceremony is performed daily in the garden. Rooms are decorated with local textiles and handicrafts, creating an authentic Ethiopian atmosphere.",
        "latitude": 9.0200,
        "longitude": 38.7700,
        "address": "Bole Medhanialem, Addis Ababa",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "rating": 4.30,
        "review_count": 45,
        "price_per_night": 45.00,
        "currency": "USD",
        "amenities": ["Garden", "Free Breakfast", "Free WiFi", "Coffee Ceremony", "Laundry"],
        "phone": "+251 11 663 4455",
        "is_active": True,
    },
]

# Transport Providers
TRANSPORT = [
    {
        "name": "Ride Ethiopia",
        "provider_type": "ride_share",
        "description": "Ethiopia's leading ride-hailing service, similar to Uber but locally operated. Available throughout Addis Ababa with reliable, safe drivers. App-based booking with upfront pricing.",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "price_estimate": "ETB 100-500",
        "currency": "ETB",
        "rating": 4.30,
        "review_count": 456,
        "phone": "+251 90 000 0001",
        "booking_url": "https://rideethiopia.com",
        "is_active": True,
    },
    {
        "name": "Addis Ababa Light Rail",
        "provider_type": "metro",
        "description": "Modern light rail system connecting major parts of Addis Ababa with two lines (Green and Blue). Affordable, efficient, and increasingly popular among locals and tourists. Stations near major attractions including Meskel Square, Stadium, and Tor Hailoch.",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "price_estimate": "ETB 2-6",
        "currency": "ETB",
        "rating": 3.80,
        "review_count": 234,
        "phone": "+251 11 551 2345",
        "is_active": True,
    },
    {
        "name": "Anbessa City Bus",
        "provider_type": "bus",
        "description": "Addis Ababa's public bus service covering extensive routes throughout the city. Very affordable but can be crowded. Orange buses are government-operated; blue and white minibuses are private. Good for adventurous travelers wanting authentic local experience.",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "price_estimate": "ETB 2-15",
        "currency": "ETB",
        "rating": 3.20,
        "review_count": 123,
        "is_active": True,
    },
    {
        "name": "Ethiopian Airlines Shuttle",
        "provider_type": "shuttle",
        "description": "Complimentary shuttle service for Ethiopian Airlines passengers connecting between Bole International Airport and major hotels. Comfortable, reliable, and free for transit passengers.",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "price_estimate": "Free for passengers",
        "currency": "ETB",
        "rating": 4.10,
        "review_count": 178,
        "website": "https://www.ethiopianairlines.com",
        "is_active": True,
    },
    {
        "name": "Ethio Taxi",
        "provider_type": "taxi",
        "description": "Traditional taxi service with metered yellow cabs available throughout Addis Ababa. Can be hailed on street or booked by phone. Drivers generally speak basic English and know major tourist destinations well.",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "price_estimate": "ETB 150-400 per trip",
        "currency": "ETB",
        "rating": 3.90,
        "review_count": 345,
        "phone": "+251 11 111 1111",
        "is_active": True,
    },
    {
        "name": "ABC Car Rental",
        "provider_type": "car_rental",
        "description": "Premium car rental service offering vehicles with or without drivers. Recommended for tourists wanting to explore beyond Addis Ababa. Provides 4x4 vehicles suitable for Ethiopian terrain.",
        "city": "Addis Ababa",
        "country": "Ethiopia",
        "price_estimate": "$50-150/day",
        "currency": "USD",
        "rating": 4.20,
        "review_count": 67,
        "phone": "+251 11 618 3434",
        "website": "https://www.abccarrental.com",
        "is_active": True,
    },
]


class Command(BaseCommand):
    help = 'Seed Ethiopian Orthodox tourist attractions and comprehensive Addis Ababa data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.clear_existing_data()
        
        self.stdout.write(self.style.SUCCESS('Starting Ethiopian tourism data seeding...'))
        
        # Create admin user if not exists
        admin_user = self.create_admin_user()
        
        # Create access levels
        self.create_access_levels()
        
        # Create admin settings
        self.create_admin_settings(admin_user)
        
        # Create cities
        addis_city = self.create_cities()
        
        # Create categories
        categories = self.create_categories()
        
        # Create attractions
        attractions = self.create_attractions(addis_city, categories)
        
        # Create travel info for attractions
        self.create_travel_info(attractions)
        
        # Create accommodations
        accommodations = self.create_accommodations()
        
        # Create transport providers
        transport_providers = self.create_transport_providers(attractions)
        
        # Create reviews
        # self.create_reviews(admin_user, attractions, accommodations, transport_providers)
        
        self.stdout.write(self.style.SUCCESS('\n✅ Ethiopian tourism data seeding completed successfully!'))
        self.stdout.write(self.style.SUCCESS(f'   - {len(attractions)} attractions created'))
        self.stdout.write(self.style.SUCCESS(f'   - {len(accommodations)} accommodations created'))
        self.stdout.write(self.style.SUCCESS(f'   - {len(transport_providers)} transport providers created'))
        self.stdout.write(self.style.SUCCESS('   - Categories, cities, reviews, and settings configured'))

    def clear_existing_data(self):
        """Clear existing data in correct order."""
        self.stdout.write(self.style.WARNING('Clearing existing data...'))
        
        from apps.reviews.models import Review, ReviewHelpful, ReviewReport
        from apps.attractions.models import Attraction, City, Category, SafetyAndHealth, CultureAndEtiquette, HealthGuide, EntryRequirement
        from apps.accommodations.models import Accommodation
        from apps.transport.models import TransportProvider
        from apps.admin_config.models import AdminSettings, AccessLevel, AuditLog
        
        ReviewReport.objects.all().delete()
        ReviewHelpful.objects.all().delete()
        Review.objects.all().delete()
        SafetyAndHealth.objects.all().delete()
        CultureAndEtiquette.objects.all().delete()
        HealthGuide.objects.all().delete()
        EntryRequirement.objects.all().delete()
        Accommodation.objects.all().delete()
        TransportProvider.objects.all().delete()
        Attraction.objects.all().delete()
        Category.objects.all().delete()
        City.objects.all().delete()
        
        self.stdout.write(self.style.WARNING('Existing data cleared.'))

    def create_admin_user(self):
        """Create admin user if not exists."""
        admin, created = User.objects.get_or_create(
            email='admin@Tour251.com',
            defaults={
                'username': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'role': 'admin',
                'phone': '+251 91 234 5678',
                'bio': 'System Administrator for Tour251 Ethiopia',
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('✓ Admin user created (admin@Tour251.com / admin123)'))
        return admin

    def create_access_levels(self):
        """Create default access levels."""
        from apps.admin_config.models import AccessLevel
        
        levels = [
            {
                'role': 'admin',
                'permission': 'admin',
                'can_manage_attractions': True,
                'can_manage_accommodations': True,
                'can_manage_transport': True,
                'can_manage_users': True,
                'can_manage_settings': True,
                'can_view_analytics': True,
                'can_moderate_reviews': True,
                'can_manage_reviews': True,
                'api_access': True,
                'max_api_requests_per_hour': 10000,
            },
            {
                'role': 'manager',
                'permission': 'manage',
                'can_manage_attractions': True,
                'can_manage_accommodations': True,
                'can_manage_transport': True,
                'can_manage_users': False,
                'can_manage_settings': False,
                'can_view_analytics': True,
                'can_moderate_reviews': True,
                'can_manage_reviews': True,
                'api_access': True,
                'max_api_requests_per_hour': 5000,
            },
            {
                'role': 'editor',
                'permission': 'edit',
                'can_manage_attractions': True,
                'can_manage_accommodations': True,
                'can_manage_transport': True,
                'can_manage_users': False,
                'can_manage_settings': False,
                'can_view_analytics': False,
                'can_moderate_reviews': False,
                'can_manage_reviews': False,
                'api_access': True,
                'max_api_requests_per_hour': 2000,
            },
            {
                'role': 'viewer',
                'permission': 'view',
                'can_manage_attractions': False,
                'can_manage_accommodations': False,
                'can_manage_transport': False,
                'can_manage_users': False,
                'can_manage_settings': False,
                'can_view_analytics': False,
                'can_moderate_reviews': False,
                'can_manage_reviews': False,
                'api_access': True,
                'max_api_requests_per_hour': 1000,
            },
        ]
        
        created = 0
        for level_data in levels:
            obj, was_created = AccessLevel.objects.get_or_create(
                role=level_data['role'],
                defaults=level_data
            )
            if was_created:
                created += 1
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'✓ {created} access levels created'))

    def create_admin_settings(self, user):
        """Create default admin settings."""
        from apps.admin_config.models import AdminSettings
        
        settings, created = AdminSettings.objects.get_or_create(
            pk=1,
            defaults={
                'nearby_distance_km': Decimal('10.0'),
                'nearby_max_results': 5,
                'weather_cache_minutes': 30,
                'default_ai_provider': 'openai',
                'ai_max_tokens': 500,
                'api_rate_limit_per_minute': 100,
                'authenticated_rate_limit': 1000,
                'max_featured_attractions': 10,
                'maintenance_mode': False,
                'site_name': 'Tour251 Ethiopia',
                'meta_title': 'Tour251 Ethiopia - Discover Ethiopian Orthodox Heritage',
                'meta_description': 'Explore Ethiopia\'s ancient Orthodox churches, cultural treasures, and vibrant cities.',
                'updated_by': user,
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS('✓ Admin settings configured'))

    def create_cities(self):
        """Create Ethiopian cities."""
        cities_data = [
            {
                'name': 'Addis Ababa',
                'country': 'Ethiopia',
                'description': 'Addis Ababa, meaning "New Flower" in Amharic, is the vibrant capital of Ethiopia and the diplomatic capital of Africa. Founded in 1886 by Emperor Menelik II, it sits at 2,355m altitude in the Ethiopian highlands, making it one of the highest capitals in the world. The city blends ancient Orthodox Christian traditions with modern African urban life.',
                'latitude': 9.0320,
                'longitude': 38.7469,
                'timezone': 'Africa/Addis_Ababa (EAT, UTC+3)',
                'language': 'Amharic (official), English widely spoken',
                'currency': 'Ethiopian Birr (ETB)',
                'power_outlet': 'Type C, E, F (220V, 50Hz)',
            },
            {
                'name': 'Lalibela',
                'country': 'Ethiopia',
                'description': 'Lalibela is a holy town famous for its 11 medieval monolithic rock-hewn churches, designated as a UNESCO World Heritage site. Known as the "New Jerusalem," it remains one of Ethiopia\'s holiest cities and the most important center of Ethiopian Orthodox pilgrimage.',
                'latitude': 12.0317,
                'longitude': 39.0450,
                'timezone': 'Africa/Addis_Ababa (EAT, UTC+3)',
                'language': 'Amharic',
                'currency': 'Ethiopian Birr (ETB)',
            },
            {
                'name': 'Debre Libanos',
                'country': 'Ethiopia',
                'description': 'Debre Libanos is a monastic complex founded in the 13th century by Saint Tekle Haymanot. Located on a dramatic escarpment overlooking the Jemma River gorge, it combines profound spiritual significance with stunning natural beauty.',
                'latitude': 9.6927,
                'longitude': 38.8609,
                'timezone': 'Africa/Addis_Ababa (EAT, UTC+3)',
                'language': 'Amharic, Oromo',
                'currency': 'Ethiopian Birr (ETB)',
            },
        ]
        
        cities = {}
        for city_data in cities_data:
            city, created = City.objects.get_or_create(
                name=city_data['name'],
                defaults=city_data
            )
            cities[city_data['name']] = city
        
        self.stdout.write(self.style.SUCCESS(f'✓ {len(cities)} cities created'))
        return cities

    def create_categories(self):
        """Create attraction categories."""
        category_data = [
            {'name': 'religious', 'icon': '⛪', 'description': 'Religious sites, churches, cathedrals, and spiritual destinations'},
            {'name': 'historical', 'icon': '🏛️', 'description': 'Historical landmarks, monuments, and heritage sites'},
            {'name': 'cultural', 'icon': '🎭', 'description': 'Cultural centers, museums, and traditional experiences'},
            {'name': 'natural', 'icon': '🏔️', 'description': 'Natural wonders, parks, mountains, and scenic areas'},
            {'name': 'museum', 'icon': '🏛️', 'description': 'Museums, galleries, and exhibition spaces'},
            {'name': 'shopping', 'icon': '🛍️', 'description': 'Markets, shopping centers, and retail districts'},
            {'name': 'park', 'icon': '🌳', 'description': 'Parks, gardens, and recreational areas'},
            {'name': 'adventure', 'icon': '🧗', 'description': 'Adventure activities, hiking trails, and outdoor experiences'},
        ]
        
        categories = {}
        for cat_data in category_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories[cat_data['name']] = category
        
        self.stdout.write(self.style.SUCCESS(f'✓ {len(categories)} categories created'))
        return categories

    def create_attractions(self, cities, categories):
        """Create attractions with all data."""
        attractions_list = []
        
        for idx, church_data in enumerate(ATTRACTIONS):
            city = cities.get(church_data.get('city', 'Addis Ababa'))
            
            attraction, created = Attraction.objects.get_or_create(
                slug=slugify(church_data['name']),
                defaults={
                    'name': church_data['name'],
                    'description': church_data['description'],
                    'short_description': church_data['short_description'],
                    'city': city,
                    'latitude': church_data['latitude'],
                    'longitude': church_data['longitude'],
                    'address': church_data.get('address', ''),
                    'rating': Decimal(str(church_data.get('rating', 4.0))),
                    'review_count': church_data.get('review_count', 0),
                    'price_range': church_data.get('price_range', '$'),
                    'opening_hours': church_data.get('opening_hours', {}),
                    'duration_minutes': church_data.get('duration_minutes', 60),
                    'best_time_to_visit': church_data.get('best_time_to_visit', ''),
                    'peak_hours': church_data.get('peak_hours', []),
                    'status': church_data.get('status', 'active'),
                    'is_featured': church_data.get('is_featured', False),
                    'featured_order': church_data.get('featured_order', 0),
                    'video_url': church_data.get('video_url', ''),
                }
            )
            
            # Add categories
            for cat_name in church_data.get('category', []):
                if cat_name in categories:
                    attraction.categories.add(categories[cat_name])
            
            attractions_list.append(attraction)
            
            if created:
                self.stdout.write(f'  ✓ Created: {attraction.name}')
        
        self.stdout.write(self.style.SUCCESS(f'✓ {len(attractions_list)} attractions created'))
        return attractions_list

    def create_travel_info(self, attractions):
        """Create safety, culture, health, and entry info for attractions."""
        from apps.attractions.models import SafetyAndHealth, CultureAndEtiquette, HealthGuide, EntryRequirement
        
        safety_count = 0
        culture_count = 0
        health_count = 0
        entry_count = 0
        
        for attraction in attractions:
            # Find matching data
            church_data = next(
                (c for c in ATTRACTIONS if slugify(c['name']) == attraction.slug),
                None
            )
            
            if not church_data:
                continue
            
            # Create Safety & Health info
            safety_data = church_data.get('safety_health', {})
            if safety_data:
                SafetyAndHealth.objects.get_or_create(
                    attraction=attraction,
                    defaults={
                        'safety_rating': safety_data.get('safety_rating', 'low'),
                        'safety_description': safety_data.get('safety_description', ''),
                        'emergency_contacts': safety_data.get('emergency_contacts', {}),
                        'nearest_hospital': safety_data.get('nearest_hospital', ''),
                        'nearest_police': safety_data.get('nearest_police', ''),
                        'altitude_meters': safety_data.get('altitude_meters'),
                        'wheelchair_accessible': safety_data.get('wheelchair_accessible', False),
                        'accessibility_features': safety_data.get('accessibility_features', []),
                        'covid_guidelines': safety_data.get('covid_guidelines', ''),
                    }
                )
                safety_count += 1
            
            # Create Culture & Etiquette info
            culture_data = church_data.get('culture_etiquette', {})
            if culture_data:
                CultureAndEtiquette.objects.get_or_create(
                    attraction=attraction,
                    defaults={
                        'cultural_significance': culture_data.get('cultural_significance', ''),
                        'historical_background': culture_data.get('historical_background', ''),
                        'local_customs': culture_data.get('local_customs', []),
                        'dress_code': culture_data.get('dress_code', ''),
                        'dress_code_strictness': culture_data.get('dress_code_strictness', 'casual'),
                        'photography_allowed': culture_data.get('photography_allowed', True),
                        'photography_restrictions': culture_data.get('photography_restrictions', ''),
                        'flash_photography': culture_data.get('flash_photography', True),
                        'tripod_allowed': culture_data.get('tripod_allowed', False),
                        'tipping_custom': culture_data.get('tipping_custom', ''),
                        'greeting_custom': culture_data.get('greeting_custom', ''),
                        'language_tips': culture_data.get('language_tips', []),
                        'religious_sensitivity': culture_data.get('religious_sensitivity', ''),
                        'sacred_sites_info': culture_data.get('sacred_sites_info', ''),
                        'dining_etiquette': culture_data.get('dining_etiquette', ''),
                        'bargaining_accepted': culture_data.get('bargaining_accepted', False),
                        'bargaining_tips': culture_data.get('bargaining_tips', ''),
                    }
                )
                culture_count += 1
            
            # Create Health Guide info
            health_data = church_data.get('health_guide', {})
            if health_data:
                HealthGuide.objects.get_or_create(
                    attraction=attraction,
                    defaults={
                        'nearest_hospital': health_data.get('nearest_hospital', ''),
                        'hospital_distance_km': health_data.get('hospital_distance_km'),
                        'nearest_pharmacy': health_data.get('nearest_pharmacy', ''),
                        'pharmacy_distance_km': health_data.get('pharmacy_distance_km'),
                        'altitude_sickness_risk': health_data.get('altitude_sickness_risk', False),
                        'altitude_warning': health_data.get('altitude_warning', ''),
                        'mosquito_borne_diseases': health_data.get('mosquito_borne_diseases', False),
                        'mosquito_prevention': health_data.get('mosquito_prevention', ''),
                        'tap_water_safe': health_data.get('tap_water_safe', False),
                        'water_advisory': health_data.get('water_advisory', 'Drink bottled or boiled water only.'),
                        'food_safety_tips': health_data.get('food_safety_tips', ''),
                        'travel_insurance_recommended': health_data.get('travel_insurance_recommended', True),
                        'insurance_tips': health_data.get('insurance_tips', ''),
                        'emergency_phrases': health_data.get('emergency_phrases', {}),
                        'sun_protection_needed': health_data.get('sun_protection_needed', True),
                        'heat_stroke_risk': health_data.get('heat_stroke_risk', False),
                        'cold_exposure_risk': health_data.get('cold_exposure_risk', False),
                    }
                )
                health_count += 1
            
            # Create Entry Requirements info
            entry_data = church_data.get('entry_requirements', {})
            if entry_data:
                EntryRequirement.objects.get_or_create(
                    attraction=attraction,
                    defaults={
                        'has_entry_fee': entry_data.get('has_entry_fee', False),
                        'adult_price': entry_data.get('adult_price'),
                        'student_price': entry_data.get('student_price'),
                        'currency': entry_data.get('currency', 'ETB'),
                        'advance_booking_required': entry_data.get('advance_booking_required', False),
                        'booking_url': entry_data.get('booking_url', ''),
                        'ticket_validity': entry_data.get('ticket_validity', ''),
                        'passport_required': entry_data.get('passport_required', False),
                        'id_required': entry_data.get('id_required', False),
                        'children_allowed': entry_data.get('children_allowed', True),
                        'guided_tour_available': entry_data.get('guided_tour_available', False),
                        'group_discounts': entry_data.get('group_discounts', False),
                        'disability_discount': entry_data.get('disability_discount', False),
                    }
                )
                entry_count += 1
        
        self.stdout.write(self.style.SUCCESS(
            f'✓ Travel info created: {safety_count} safety, {culture_count} culture, {health_count} health, {entry_count} entry'
        ))

    def create_accommodations(self):
        """Create accommodation listings."""
        accommodations = []
        
        for acc_data in ACCOMMODATIONS:
            accommodation, created = Accommodation.objects.get_or_create(
                slug=slugify(acc_data['name']),
                defaults={
                    'name': acc_data['name'],
                    'accommodation_type': acc_data['accommodation_type'],
                    'description': acc_data['description'],
                    'latitude': acc_data['latitude'],
                    'longitude': acc_data['longitude'],
                    'address': acc_data.get('address', ''),
                    'city': acc_data.get('city', 'Addis Ababa'),
                    'country': acc_data.get('country', 'Ethiopia'),
                    'rating': Decimal(str(acc_data.get('rating', 4.0))),
                    'review_count': acc_data.get('review_count', 0),
                    'price_per_night': acc_data.get('price_per_night'),
                    'currency': acc_data.get('currency', 'USD'),
                    'amenities': acc_data.get('amenities', []),
                    'phone': acc_data.get('phone', ''),
                    'email': acc_data.get('email', ''),
                    'website': acc_data.get('website', ''),
                    'booking_url': acc_data.get('booking_url', ''),
                    'is_active': acc_data.get('is_active', True),
                }
            )
            accommodations.append(accommodation)
            
            if created:
                self.stdout.write(f'  ✓ Created: {accommodation.name} ({accommodation.accommodation_type})')
        
        self.stdout.write(self.style.SUCCESS(f'✓ {len(accommodations)} accommodations created'))
        return accommodations

    def create_transport_providers(self, attractions):
        """Create transport providers and link to attractions."""
        transport_providers = []
        
        for transport_data in TRANSPORT:
            provider, created = TransportProvider.objects.get_or_create(
                slug=slugify(transport_data['name']),
                defaults={
                    'name': transport_data['name'],
                    'provider_type': transport_data['provider_type'],
                    'description': transport_data['description'],
                    'city': transport_data.get('city', 'Addis Ababa'),
                    'country': transport_data.get('country', 'Ethiopia'),
                    'price_estimate': transport_data.get('price_estimate', ''),
                    'currency': transport_data.get('currency', 'ETB'),
                    'rating': Decimal(str(transport_data.get('rating', 4.0))),
                    'review_count': transport_data.get('review_count', 0),
                    'phone': transport_data.get('phone', ''),
                    'email': transport_data.get('email', ''),
                    'website': transport_data.get('website', ''),
                    'booking_url': transport_data.get('booking_url', ''),
                    'is_active': transport_data.get('is_active', True),
                }
            )
            transport_providers.append(provider)
            
            # Link to relevant attractions (Addis-based providers to Addis attractions)
            if provider.city == 'Addis Ababa':
                addis_attractions = [a for a in attractions if a.city and a.city.name == 'Addis Ababa']
                provider.attractions.add(*addis_attractions[:min(5, len(addis_attractions))])
            
            if created:
                self.stdout.write(f'  ✓ Created: {provider.name} ({provider.provider_type})')
        
        self.stdout.write(self.style.SUCCESS(f'✓ {len(transport_providers)} transport providers created'))
        return transport_providers


    # def create_reviews(self, admin_user, attractions, accommodations, transport_providers):
        """Create sample approved reviews."""
        from apps.reviews.models import Review
        from django.contrib.contenttypes.models import ContentType
        
        attraction_ct = ContentType.objects.get_for_model(Attraction)
        accommodation_ct = ContentType.objects.get_for_model(Accommodation)
        transport_ct = ContentType.objects.get_for_model(TransportProvider)
        
        # Create sample users for reviews
        reviewers = []
        review_names = [
            {'email': 'traveler1@example.com', 'username': 'ethiopia_explorer'},
            {'email': 'traveler2@example.com', 'username': 'wanderlust_addis'},
            {'email': 'traveler3@example.com', 'username': 'pilgrim_soul'},
            {'email': 'traveler4@example.com', 'username': 'history_buff'},
            {'email': 'traveler5@example.com', 'username': 'cultural_tourist'},
        ]
        
        for user_data in review_names:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'username': user_data['username'],
                    'role': 'viewer',
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            reviewers.append(user)
        
        # Ethiopian-themed review templates
        review_templates = [
            {
                'title': 'Spiritually transformative experience',
                'body': 'Visiting the Ethiopian Orthodox churches was the highlight of my trip. The ancient traditions, the beautiful chanting, and the profound sense of history moved me deeply. Make sure to attend an early morning service for the full experience.',
                'rating': 5.0,
                'visit_type': 'solo',
            },
            {
                'title': 'Architectural marvels and living history',
                'body': 'The rock-hewn churches are unlike anything I\'ve ever seen. These are not museum pieces but living, breathing centers of worship that have been in continuous use for over 800 years. The priests were welcoming and happy to explain the significance of the artifacts.',
                'rating': 4.8,
                'visit_type': 'couple',
            },
            {
                'title': 'Beautiful but prepare for altitude',
                'body': 'Addis Ababa and the surrounding areas are absolutely beautiful and culturally rich. However, the altitude caught me off guard. Take it easy your first day and drink plenty of water. The churches are stunning and worth every step.',
                'rating': 4.5,
                'visit_type': 'family',
            },
            {
                'title': 'Authentic Ethiopian hospitality',
                'body': 'What made this experience special wasn\'t just the incredible historical sites, but the warmth of the Ethiopian people. At every church, we were greeted with smiles and genuine hospitality. The traditional coffee ceremony after church service was a beautiful touch.',
                'rating': 5.0,
                'visit_type': 'group',
            },
            {
                'title': 'A photographer\'s paradise',
                'body': 'The intricate details of the church architecture, the colorful ceremonial robes, the dramatic landscapes - Ethiopia is a photographer\'s dream. Remember to ask permission before photographing people during worship. Some areas restrict photography.',
                'rating': 4.7,
                'visit_type': 'solo',
            },
            {
                'title': 'Convenient and comfortable stay',
                'body': 'This accommodation provided everything we needed for our stay in Addis Ababa. The staff were incredibly helpful in arranging transportation to the churches and suggesting the best times to visit. The traditional Ethiopian breakfast was a great start to each day.',
                'rating': 4.5,
                'visit_type': 'couple',
            },
            {
                'title': 'Great location for church tours',
                'body': 'Located conveniently for visiting the major cathedrals in Addis Ababa. The hotel arranged an excellent guide who spoke perfect English and had deep knowledge of Ethiopian Orthodox traditions. Highly recommended for religious tourism.',
                'rating': 4.3,
                'visit_type': 'solo',
            },
            {
                'title': 'Reliable transport for pilgrimage sites',
                'body': 'Used this service to visit churches across Addis Ababa. Drivers were professional, knew the routes well, and were respectful of the religious sites. The ability to book in advance gave us peace of mind during our pilgrimage.',
                'rating': 4.2,
                'visit_type': 'group',
            },
        ]
        
        review_count = 0
        
        # Create reviews for attractions
        for attraction in attractions[:5]:  # Top 5 attractions
            for i, template in enumerate(review_templates[:4]):  # 4 reviews per attraction
                if i >= len(reviewers):
                    break
                
                review, created = Review.objects.get_or_create(
                    user=reviewers[i],
                    content_type=attraction_ct,
                    object_id=attraction.id,
                    defaults={
                        'title': template['title'],
                        'body': template['body'],
                        'rating': Decimal(str(template['rating'])),
                        'status': 'approved',
                        'is_verified_visit': True,
                        'visit_type': template.get('visit_type', 'solo'),
                        'visit_date': date.today() - timedelta(days=random.randint(5, 60)),
                        'sub_ratings': {
                            'value': Decimal(str(round(random.uniform(3.5, 5.0), 1))),
                            'atmosphere': Decimal(str(round(random.uniform(4.0, 5.0), 1))),
                            'accessibility': Decimal(str(round(random.uniform(3.0, 5.0), 1))),
                        },
                    }
                )
                if created:
                    review_count += 1
        
        # Create reviews for accommodations
        for accommodation in accommodations[:3]:
            for i in range(2):
                if i >= len(reviewers):
                    break
                
                template = review_templates[5 + min(i, 1)]
                review, created = Review.objects.get_or_create(
                    user=reviewers[i + 2],
                    content_type=accommodation_ct,
                    object_id=accommodation.id,
                    defaults={
                        'title': template['title'],
                        'body': template['body'],
                        'rating': Decimal(str(template['rating'])),
                        'status': 'approved',
                        'is_verified_visit': True,
                        'visit_type': template.get('visit_type', 'couple'),
                        'visit_date': date.today() - timedelta(days=random.randint(5, 30)),
                        'sub_ratings': {
                            'cleanliness': Decimal(str(round(random.uniform(3.5, 5.0), 1))),
                            'service': Decimal(str(round(random.uniform(4.0, 5.0), 1))),
                            'location': Decimal(str(round(random.uniform(3.5, 5.0), 1))),
                            'value': Decimal(str(round(random.uniform(3.5, 4.5), 1))),
                        },
                    }
                )
                if created:
                    review_count += 1
        
        # Create reviews for transport
        for transport in transport_providers[:2]:
            if len(reviewers) < 3:
                break
            
            template = review_templates[7]
            review, created = Review.objects.get_or_create(
                user=reviewers[0],
                content_type=transport_ct,
                object_id=transport.id,
                defaults={
                    'title': template['title'],
                    'body': template['body'],
                    'rating': Decimal(str(template['rating'])),
                    'status': 'approved',
                    'is_verified_visit': True,
                    'visit_type': 'group',
                    'visit_date': date.today() - timedelta(days=random.randint(5, 20)),
                    'sub_ratings': {
                        'punctuality': Decimal(str(round(random.uniform(3.5, 4.5), 1))),
                        'comfort': Decimal(str(round(random.uniform(3.5, 4.5), 1))),
                        'safety': Decimal(str(round(random.uniform(4.0, 5.0), 1))),
                    },
                }
            )
            if created:
                review_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'✓ {review_count} reviews created from {len(reviewers)} reviewers'))
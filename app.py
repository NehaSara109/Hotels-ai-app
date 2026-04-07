from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import sqlite3
import hashlib
import jwt
import datetime
import json
import os
import shutil

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# JWT Secret Key
SECRET_KEY = "your-secret-key-here-change-in-production"

# JWT Configuration
app.config['JWT_SECRET_KEY'] = SECRET_KEY
jwt_manager = JWTManager(app)

# Database file
BUNDLED_DATABASE = "hotels.db"
RUNTIME_DIR = ".runtime"
DATABASE = os.path.join(RUNTIME_DIR, "hotels.db")


def resolve_database_path():
    os.makedirs(RUNTIME_DIR, exist_ok=True)

    if not os.path.exists(DATABASE):
        shutil.copyfile(BUNDLED_DATABASE, DATABASE)

    return DATABASE

# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect(resolve_database_path())

def ensure_column(cursor, table_name, column_name, definition):
    cursor.execute(f"PRAGMA table_info({table_name})")
    existing_columns = {row[1] for row in cursor.fetchall()}
    if column_name not in existing_columns:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}")

def backfill_sample_hotel_metadata(cursor):
    metadata_by_name = {
        "Business Inn": {
            "property_type": "Hotel",
            "room_type": "Private room",
            "max_guests": 2,
            "bedrooms": 1,
            "bathrooms": 1,
            "host_name": "Rahul Mehta",
            "host_image": "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.5,
            "is_superhost": 0,
            "instant_book": 1,
            "house_rules": json.dumps(["No smoking", "Quiet hours after 10 PM", "Valid ID required"]),
            "cancellation_policy": "Moderate",
            "check_in_time": "13:00",
            "check_out_time": "11:00",
            "rooms_available": 5
        },
        "Family Resort": {
            "property_type": "Resort",
            "room_type": "Entire place",
            "max_guests": 5,
            "bedrooms": 2,
            "bathrooms": 2,
            "host_name": "Ananya Dsouza",
            "host_image": "https://images.unsplash.com/photo-1494790108755-2616b612b786?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.7,
            "is_superhost": 1,
            "instant_book": 1,
            "house_rules": json.dumps(["Family friendly", "No loud parties", "Pool closes at 9 PM"]),
            "cancellation_policy": "Flexible",
            "check_in_time": "14:00",
            "check_out_time": "11:00",
            "rooms_available": 4
        },
        "Luxury Work Hub": {
            "property_type": "Apartment",
            "room_type": "Entire place",
            "max_guests": 3,
            "bedrooms": 1,
            "bathrooms": 1,
            "host_name": "Nikhil Arora",
            "host_image": "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.6,
            "is_superhost": 1,
            "instant_book": 1,
            "house_rules": json.dumps(["No smoking", "Suitable for work stays", "Pets not allowed"]),
            "cancellation_policy": "Strict",
            "check_in_time": "15:00",
            "check_out_time": "10:00",
            "rooms_available": 2
        },
        "Budget Family Stay": {
            "property_type": "Apartment",
            "room_type": "Entire place",
            "max_guests": 4,
            "bedrooms": 2,
            "bathrooms": 1,
            "host_name": "Sneha Kapoor",
            "host_image": "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.3,
            "is_superhost": 0,
            "instant_book": 1,
            "house_rules": json.dumps(["Family stay preferred", "No parties", "Quiet building"]),
            "cancellation_policy": "Flexible",
            "check_in_time": "12:00",
            "check_out_time": "10:00",
            "rooms_available": 6
        },
        "Grand Palace Hotel": {
            "property_type": "Hotel",
            "room_type": "Private room",
            "max_guests": 3,
            "bedrooms": 1,
            "bathrooms": 1,
            "host_name": "Palak Singh",
            "host_image": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.8,
            "is_superhost": 1,
            "instant_book": 1,
            "house_rules": json.dumps(["No outside visitors after 10 PM", "No smoking"]),
            "cancellation_policy": "Moderate",
            "check_in_time": "14:00",
            "check_out_time": "11:00",
            "rooms_available": 8
        },
        "Mountain View Resort": {
            "property_type": "Resort",
            "room_type": "Entire place",
            "max_guests": 6,
            "bedrooms": 3,
            "bathrooms": 2,
            "host_name": "Karan Thakur",
            "host_image": "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.8,
            "is_superhost": 1,
            "instant_book": 0,
            "house_rules": json.dumps(["Respect mountain quiet hours", "Bonfire only in designated area"]),
            "cancellation_policy": "Flexible",
            "check_in_time": "13:00",
            "check_out_time": "11:00",
            "rooms_available": 3
        },
        "Heritage Haveli": {
            "property_type": "Villa",
            "room_type": "Entire place",
            "max_guests": 8,
            "bedrooms": 4,
            "bathrooms": 3,
            "host_name": "Mira Rathore",
            "host_image": "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.9,
            "is_superhost": 1,
            "instant_book": 0,
            "house_rules": json.dumps(["No loud parties", "Shoes off in heritage wing", "Respect local staff"]),
            "cancellation_policy": "Moderate",
            "check_in_time": "14:00",
            "check_out_time": "11:00",
            "rooms_available": 1
        },
        "Beachfront Villa": {
            "property_type": "Villa",
            "room_type": "Entire place",
            "max_guests": 10,
            "bedrooms": 4,
            "bathrooms": 4,
            "host_name": "Aisha Fernandes",
            "host_image": "https://images.unsplash.com/photo-1580489944761-15a19d654956?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.9,
            "is_superhost": 1,
            "instant_book": 1,
            "house_rules": json.dumps(["No smoking indoors", "Pool closes at 11 PM", "Events on request only"]),
            "cancellation_policy": "Strict",
            "check_in_time": "15:00",
            "check_out_time": "10:00",
            "rooms_available": 1
        },
        "Urban Boutique Hotel": {
            "property_type": "Hotel",
            "room_type": "Private room",
            "max_guests": 2,
            "bedrooms": 1,
            "bathrooms": 1,
            "host_name": "Zara Khan",
            "host_image": "https://images.unsplash.com/photo-1488426862026-3ee34a7d66df?w=100&h=100&fit=crop&crop=face",
            "host_rating": 4.6,
            "is_superhost": 0,
            "instant_book": 1,
            "house_rules": json.dumps(["No smoking", "Quiet hours after 11 PM"]),
            "cancellation_policy": "Moderate",
            "check_in_time": "14:00",
            "check_out_time": "11:00",
            "rooms_available": 7
        },
        "Eco Resort": {
            "property_type": "Resort",
            "room_type": "Entire place",
            "max_guests": 4,
            "bedrooms": 2,
            "bathrooms": 2,
            "host_name": "Devika Nair",
            "host_image": "https://images.unsplash.com/photo-1494790108755-2616b332c5?auto=format&fit=crop&w=100&q=80",
            "host_rating": 4.7,
            "is_superhost": 1,
            "instant_book": 0,
            "house_rules": json.dumps(["Eco-friendly toiletries only", "Respect quiet nature zones"]),
            "cancellation_policy": "Flexible",
            "check_in_time": "13:00",
            "check_out_time": "11:00",
            "rooms_available": 4
        }
    }

    for hotel_name, metadata in metadata_by_name.items():
        cursor.execute("""
            UPDATE hotels
            SET property_type = ?,
                room_type = ?,
                max_guests = ?,
                bedrooms = ?,
                bathrooms = ?,
                host_name = ?,
                host_image = ?,
                host_rating = ?,
                is_superhost = ?,
                instant_book = ?,
                house_rules = ?,
                cancellation_policy = ?,
                check_in_time = ?,
                check_out_time = ?,
                rooms_available = COALESCE(rooms_available, ?)
            WHERE name = ?
        """, (
            metadata["property_type"],
            metadata["room_type"],
            metadata["max_guests"],
            metadata["bedrooms"],
            metadata["bathrooms"],
            metadata["host_name"],
            metadata["host_image"],
            metadata["host_rating"],
            metadata["is_superhost"],
            metadata["instant_book"],
            metadata["house_rules"],
            metadata["cancellation_policy"],
            metadata["check_in_time"],
            metadata["check_out_time"],
            metadata["rooms_available"],
            hotel_name
        ))

def ensure_additional_demo_stays(cursor):
    demo_stays = [
        (
            "Forest Canopy Treehouse", 5400, 4.8, "adventure",
            "https://images.unsplash.com/photo-1506744038136-46273834b3fb?w=400&h=250&fit=crop",
            "Coorg", "A secluded treehouse escape above the forest canopy with sunrise deck views and a nature-first stay experience.",
            json.dumps(["WiFi", "Forest View", "Breakfast", "Private Deck", "Bonfire", "Nature Trails"]),
            "Treehouse", "Entire place", 3, 1, 1,
            "Ira Joseph", "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face",
            4.9, 1, 0,
            json.dumps(["No smoking", "Quiet hours after 10 PM", "Respect wildlife", "No loud music"]),
            "Flexible", "14:00", "11:00", 12.4244, 75.7382, 1
        ),
        (
            "Pine Ridge Cabin", 6100, 4.7, "adventure",
            "https://images.unsplash.com/photo-1448375240586-882707db888b?w=400&h=250&fit=crop",
            "Shimla", "Warm wood interiors, valley-facing windows, and a private fireplace make this cabin ideal for mountain getaways.",
            json.dumps(["WiFi", "Fireplace", "Mountain View", "Parking", "Hot Water", "Balcony"]),
            "Cabin", "Entire place", 5, 2, 2,
            "Arjun Rana", "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face",
            4.8, 1, 1,
            json.dumps(["No smoking indoors", "Pets on request", "No parties", "Check-in with caretaker"]),
            "Moderate", "13:00", "11:00", 31.1048, 77.1734, 2
        )
    ]

    for stay in demo_stays:
        cursor.execute("SELECT id FROM hotels WHERE name = ?", (stay[0],))
        if cursor.fetchone():
            continue

        cursor.execute("""
            INSERT INTO hotels (
                name, price, rating, mood, image, location, description, amenities,
                property_type, room_type, max_guests, bedrooms, bathrooms,
                host_name, host_image, host_rating, is_superhost, instant_book,
                house_rules, cancellation_policy, check_in_time, check_out_time,
                latitude, longitude, rooms_available
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, stay)

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Enhanced hotels table with Airbnb-like features
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS hotels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price INTEGER NOT NULL,
        rating REAL DEFAULT 0,
        mood TEXT,
        image TEXT,
        location TEXT,
        description TEXT,
        amenities TEXT, -- JSON string of amenities
        property_type TEXT DEFAULT 'Hotel', -- Hotel, Resort, Villa, Apartment, etc.
        room_type TEXT DEFAULT 'Entire place', -- Entire place, Private room, Shared room
        max_guests INTEGER DEFAULT 2,
        bedrooms INTEGER DEFAULT 1,
        bathrooms INTEGER DEFAULT 1,
        host_name TEXT,
        host_image TEXT,
        host_rating REAL DEFAULT 0,
        is_superhost BOOLEAN DEFAULT 0,
        instant_book BOOLEAN DEFAULT 0,
        house_rules TEXT, -- JSON string of rules
        cancellation_policy TEXT DEFAULT 'Flexible',
        check_in_time TEXT DEFAULT '15:00',
        check_out_time TEXT DEFAULT '11:00',
        latitude REAL,
        longitude REAL,
        rooms_available INTEGER DEFAULT 10,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Enhanced users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        email TEXT UNIQUE,
        full_name TEXT,
        phone TEXT,
        preferences TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Add preferences column if it doesn't exist
    ensure_column(cursor, "users", "preferences", "TEXT")

    # Upgrade older hotel tables to the newer Airbnb-style schema
    hotel_columns = {
        "property_type": "TEXT DEFAULT 'Hotel'",
        "room_type": "TEXT DEFAULT 'Entire place'",
        "max_guests": "INTEGER DEFAULT 2",
        "bedrooms": "INTEGER DEFAULT 1",
        "bathrooms": "INTEGER DEFAULT 1",
        "host_name": "TEXT",
        "host_image": "TEXT",
        "host_rating": "REAL DEFAULT 0",
        "is_superhost": "BOOLEAN DEFAULT 0",
        "instant_book": "BOOLEAN DEFAULT 0",
        "house_rules": "TEXT",
        "cancellation_policy": "TEXT DEFAULT 'Flexible'",
        "check_in_time": "TEXT DEFAULT '15:00'",
        "check_out_time": "TEXT DEFAULT '11:00'",
        "latitude": "REAL",
        "longitude": "REAL",
        "rooms_available": "INTEGER DEFAULT 10"
    }
    for column_name, definition in hotel_columns.items():
        ensure_column(cursor, "hotels", column_name, definition)
    backfill_sample_hotel_metadata(cursor)
    ensure_additional_demo_stays(cursor)

    # Enhanced bookings table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        hotel_id INTEGER,
        check_in_date TEXT NOT NULL,
        check_out_date TEXT NOT NULL,
        guests INTEGER DEFAULT 1,
        total_price INTEGER,
        status TEXT DEFAULT 'confirmed',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (hotel_id) REFERENCES hotels (id)
    )
    """)

    # Reviews table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        hotel_id INTEGER,
        rating INTEGER CHECK(rating >= 1 AND rating <= 5),
        comment TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (hotel_id) REFERENCES hotels (id)
    )
    """)

    # Favorites table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        hotel_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (hotel_id) REFERENCES hotels (id),
        UNIQUE(user_id, hotel_id)
    )
    """)

    # Insert sample hotels with enhanced data if not exists
    cursor.execute("SELECT COUNT(*) FROM hotels")
    if cursor.fetchone()[0] == 0:
        hotels = [
            ("Luxury Beach Villa", 8500, 4.9, "luxury", "https://images.unsplash.com/photo-1613490493576-7fde63acd811?w=400&h=250&fit=crop",
             "Malibu, California", "Stunning beachfront villa with panoramic ocean views, private infinity pool, and world-class amenities.",
             '["WiFi", "Pool", "Beach Access", "Spa", "Chef Kitchen", "Ocean View", "Private Terrace", "Jacuzzi"]',
             "Villa", "Entire place", 8, 4, 3, "Sarah Johnson", "https://images.unsplash.com/photo-1494790108755-2616b612b786?w=100&h=100&fit=crop&crop=face", 4.8, 1, 1,
             '["No smoking", "No pets", "No parties", "Check-in after 4 PM"]', "Flexible", "16:00", "10:00", 34.0259, -118.7798, 1),
            
            ("Cozy Downtown Loft", 3200, 4.7, "boutique", "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=400&h=250&fit=crop",
             "Manhattan, New York", "Modern loft in the heart of NYC with exposed brick, high ceilings, and city skyline views.",
             '["WiFi", "City View", "Gym Access", "Rooftop", "Dishwasher", "Washer/Dryer"]',
             "Apartment", "Entire place", 4, 2, 1, "Michael Chen", "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop&crop=face", 4.6, 0, 1,
             '["No smoking", "Self check-in", "Quiet hours 10 PM - 8 AM"]', "Moderate", "15:00", "11:00", 40.7589, -73.9851, 1),
            
            ("Mountain Cabin Retreat", 4200, 4.8, "adventure", "https://images.unsplash.com/photo-1449844908441-8829872d2607?w=400&h=250&fit=crop",
             "Aspen, Colorado", "Rustic mountain cabin with hot tub, fireplace, and hiking trails right outside your door.",
             '["WiFi", "Fireplace", "Hot Tub", "Mountain View", "Hiking Trails", "Ski Access", "Fully Equipped Kitchen"]',
             "Cabin", "Entire place", 6, 3, 2, "Emma Rodriguez", "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?w=100&h=100&fit=crop&crop=face", 4.9, 1, 0,
             '["No smoking", "Pets allowed", "No parties", "Respect nature"]', "Flexible", "16:00", "11:00", 39.1911, -106.8175, 1),
            
            ("Historic Brownstone Room", 1800, 4.4, "cultural", "https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=400&h=250&fit=crop",
             "Boston, Massachusetts", "Private room in a beautifully restored 19th-century brownstone with shared common areas.",
             '["WiFi", "Shared Kitchen", "Garden", "Antique Furnishings", "Central Location"]',
             "Townhouse", "Private room", 2, 1, 1, "David Thompson", "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=100&h=100&fit=crop&crop=face", 4.5, 0, 1,
             '["No smoking", "Shared spaces", "Respectful of shared living"]', "Flexible", "14:00", "10:00", 42.3601, -71.0589, 3),
            
            ("Desert Oasis Resort", 6500, 4.6, "luxury", "https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=400&h=250&fit=crop",
             "Sedona, Arizona", "Luxury desert resort with red rock views, spa, and gourmet dining experiences.",
             '["WiFi", "Spa", "Pool", "Desert View", "Fine Dining", "Hiking", "Concierge", "Valet"]',
             "Resort", "Entire place", 10, 5, 4, "Isabella Martinez", "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=100&h=100&fit=crop&crop=face", 4.7, 1, 1,
             '["No smoking", "No pets", "Quiet hours", "Respectful of nature"]', "Moderate", "15:00", "11:00", 34.8697, -111.7610, 8),
            
            ("Urban Penthouse Suite", 5500, 4.5, "luxury", "https://images.unsplash.com/photo-1502672023488-70e25813eb80?w=400&h=250&fit=crop",
             "Miami, Florida", "Stunning penthouse with floor-to-ceiling windows, private balcony, and ocean views.",
             '["WiFi", "Ocean View", "Private Balcony", "Spa Bath", "Chef Kitchen", "Concierge", "Valet Parking"]',
             "Condo", "Entire place", 4, 2, 2, "Carlos Mendez", "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=100&h=100&fit=crop&crop=face", 4.4, 0, 1,
             '["No smoking", "No parties", "Quiet building", "Self check-in available"]', "Strict", "16:00", "10:00", 25.7617, -80.1918, 1),
            
            ("Lakefront Cottage", 3800, 4.7, "romantic", "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=400&h=250&fit=crop",
             "Lake Tahoe, California", "Charming cottage right on the lake with private dock, fireplace, and mountain views.",
             '["WiFi", "Lake Access", "Fireplace", "Private Dock", "Mountain View", "BBQ Grill", "Hot Tub"]',
             "Cottage", "Entire place", 6, 3, 2, "Rachel Green", "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop&crop=face", 4.8, 1, 0,
             '["No smoking", "Pets allowed", "Life jackets for kids", "No loud music"]', "Flexible", "15:00", "11:00", 39.0968, -120.0324, 1),
            
            ("Art Deco Boutique Hotel", 4800, 4.3, "boutique", "https://images.unsplash.com/photo-1564501049412-61c2a3083791?w=400&h=250&fit=crop",
             "Miami Beach, Florida", "Iconic Art Deco hotel with retro charm, oceanfront location, and vibrant atmosphere.",
             '["WiFi", "Oceanfront", "Pool", "Restaurant", "Bar", "Beach Access", "Vintage Decor"]',
             "Hotel", "Private room", 2, 1, 1, "Antonio Silva", "https://images.unsplash.com/photo-1560250097-0b93528c311a?w=100&h=100&fit=crop&crop=face", 4.2, 0, 1,
             '["No smoking in rooms", "Quiet hours", "No cooking in rooms"]', "Moderate", "15:00", "11:00", 25.7907, -80.1300, 12),
            
            ("Treehouse Paradise", 2900, 4.6, "adventure", "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400&h=250&fit=crop",
             "Portland, Oregon", "Unique treehouse accommodation with forest views, outdoor shower, and nature immersion.",
             '["WiFi", "Forest View", "Outdoor Shower", "Hammock", "Nature Trails", "Composting Toilet"]',
             "Treehouse", "Entire place", 3, 1, 1, "Forest Ranger Mike", "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=100&h=100&fit=crop&crop=face", 4.7, 1, 0,
             '["No smoking", "Leave no trace", "Quiet hours", "Respect wildlife"]', "Flexible", "14:00", "11:00", 45.5152, -122.6784, 1),
            
            ("Ski Chalet Luxury", 7200, 4.8, "adventure", "https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=400&h=250&fit=crop",
             "Whistler, Canada", "Luxury ski chalet with hot tub, fireplace, ski-in/ski-out access, and mountain views.",
             '["WiFi", "Ski Access", "Hot Tub", "Fireplace", "Mountain View", "Ski Storage", "Chef Kitchen", "Game Room"]',
             "Chalet", "Entire place", 12, 6, 4, "Ski Pro Amanda", "https://images.unsplash.com/photo-1580489944761-15a19d654956?w=100&h=100&fit=crop&crop=face", 4.9, 1, 1,
             '["No smoking", "Ski equipment required", "No parties", "Respect mountain rules"]', "Strict", "16:00", "10:00", 50.1163, -122.9574, 1)
        ]
        cursor.executemany("""INSERT INTO hotels (name, price, rating, mood, image, location, description, amenities, 
                           property_type, room_type, max_guests, bedrooms, bathrooms, host_name, host_image, host_rating, 
                           is_superhost, instant_book, house_rules, cancellation_policy, check_in_time, check_out_time, 
                           latitude, longitude, rooms_available) 
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", hotels)

    conn.commit()
    conn.close()

init_db()

# ---------- ROUTES ----------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login-page")
def login_page():
    return render_template("login.html")

@app.route("/admin")
def admin_page():
    return render_template("admin.html")

# ---------- AUTH ----------
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    email = data.get("email", "")
    full_name = data.get("full_name", "")

    if not username or not password:
        return jsonify({"message": "Username and password are required"}), 400

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password, email, full_name) VALUES (?, ?, ?, ?)",
            (username, hashed_password, email, full_name)
        )
        conn.commit()
        return jsonify({"message": "User created successfully"})
    except sqlite3.IntegrityError:
        return jsonify({"message": "Username or email already exists"}), 400
    finally:
        conn.close()

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Username and password are required"}), 400

    hashed_password = hashlib.sha256(password.encode()).hexdigest()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, full_name FROM users WHERE username=? AND password=?", (username, hashed_password))
    user = cursor.fetchone()
    conn.close()

    if user:
        # Generate JWT token
        token_payload = {
            'user_id': user[0],
            'username': user[1],
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }
        token = jwt.encode(token_payload, SECRET_KEY, algorithm="HS256")
        
        return jsonify({
            "token": token,
            "user": {
                "id": user[0],
                "username": user[1],
                "email": user[2],
                "full_name": user[3]
            }
        })
    else:
        return jsonify({"message": "Invalid credentials"}), 401

# ---------- VERIFY TOKEN ----------
@app.route("/verify-token", methods=["GET"])
def verify_token():
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"message": "No token provided"}), 401
    
    token = auth_header.split(' ')[1]
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload['user_id']
        
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, email, full_name FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return jsonify({
                "user": {
                    "id": user[0],
                    "username": user[1],
                    "email": user[2],
                    "full_name": user[3]
                }
            })
        else:
            return jsonify({"message": "User not found"}), 401
    except jwt.ExpiredSignatureError:
        return jsonify({"message": "Token expired"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 401

# ---------- RECOMMEND ----------
@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.json
    budget = data.get("budget")
    mood = data.get("mood")
    location = data.get("location", "")
    min_rating = data.get("min_rating", 0)
    amenities = data.get("amenities", [])

    conn = get_db()
    cursor = conn.cursor()

    # Build dynamic query
    query = """
    SELECT id, name, price, rating, mood, image, location, description, amenities, rooms_available
    FROM hotels WHERE 1=1
    """
    params = []

    if budget == "low":
        query += " AND price < 2000"
    elif budget == "medium":
        query += " AND price BETWEEN 2000 AND 5000"
    elif budget == "high":
        query += " AND price > 5000"

    if mood:
        query += " AND mood = ?"
        params.append(mood)

    if location:
        query += " AND location LIKE ?"
        params.append(f"%{location}%")

    if min_rating > 0:
        query += " AND rating >= ?"
        params.append(min_rating)

    if amenities:
        for amenity in amenities:
            query += " AND amenities LIKE ?"
            params.append(f"%{amenity}%")

    query += " ORDER BY rating DESC, price ASC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    results = []
    for row in rows:
        results.append({
            "id": row[0],
            "name": row[1],
            "price": f"₹{row[2]}",
            "rating": row[3],
            "mood": row[4],
            "image": row[5],
            "location": row[6],
            "description": row[7],
            "amenities": row[8],
            "rooms_available": row[9]
        })

    return jsonify({"results": results})

# ---------- HOTELS ----------
@app.route("/hotels", methods=["POST"])
def get_hotels():
    data = request.json or {}
    location = data.get("location", "")
    budget = data.get("budget", "")
    mood = data.get("mood", "")
    minPrice = data.get("minPrice", "")
    maxPrice = data.get("maxPrice", "")
    minRating = data.get("minRating", "")
    amenities = data.get("amenities", [])
    property_type = data.get("property_type", "") or data.get("propertyType", "")
    room_type = data.get("room_type", "") or data.get("roomType", "")
    guests = data.get("guests", "")
    check_in = data.get("check_in", "") or data.get("checkIn", "")
    check_out = data.get("check_out", "") or data.get("checkOut", "")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    query = """
        SELECT h.id, h.name, h.location, h.price, h.rating, h.image, h.description,
               h.amenities, COUNT(r.id) as review_count, h.property_type, h.room_type,
               h.max_guests, h.bedrooms, h.bathrooms, h.host_name, h.host_image,
               h.host_rating, h.is_superhost, h.instant_book, h.house_rules,
               h.cancellation_policy, h.check_in_time, h.check_out_time,
               h.latitude, h.longitude
        FROM hotels h
        LEFT JOIN reviews r ON h.id = r.hotel_id
        WHERE 1=1
    """
    params = []

    if budget:
        if budget == "low":
            query += " AND h.price < 2000"
        elif budget == "medium":
            query += " AND h.price BETWEEN 2000 AND 5000"
        elif budget == "high":
            query += " AND h.price > 5000"

    if mood:
        query += " AND h.mood = ?"
        params.append(mood)

    if location:
        query += " AND LOWER(h.location) LIKE ?"
        params.append(f"%{location.lower()}%")

    if minPrice:
        query += " AND h.price >= ?"
        params.append(float(minPrice))

    if maxPrice:
        query += " AND h.price <= ?"
        params.append(float(maxPrice))

    if minRating:
        query += " AND h.rating >= ?"
        params.append(float(minRating))

    if property_type:
        query += " AND h.property_type = ?"
        params.append(property_type)

    if room_type:
        query += " AND h.room_type = ?"
        params.append(room_type)

    if guests:
        query += " AND h.max_guests >= ?"
        params.append(int(guests))

    if amenities:
        for amenity in amenities:
            query += " AND h.amenities LIKE ?"
            params.append(f"%{amenity}%")

    query += " GROUP BY h.id ORDER BY h.rating DESC, h.price ASC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    hotels = []
    for row in rows:
        try:
            amenities_list = json.loads(row[7]) if row[7] else []
        except (json.JSONDecodeError, TypeError):
            amenities_list = [item.strip() for item in row[7].split(',')] if row[7] else []

        try:
            house_rules = json.loads(row[19]) if row[19] else []
        except (json.JSONDecodeError, TypeError):
            house_rules = [item.strip() for item in row[19].split(',')] if row[19] else []

        hotels.append({
            "id": row[0],
            "name": row[1],
            "location": row[2],
            "price": f"${row[3]}/night",
            "rating": row[4],
            "image": row[5],
            "description": row[6],
            "amenities": amenities_list,
            "review_count": row[8],
            "property_type": row[9],
            "room_type": row[10],
            "max_guests": row[11],
            "bedrooms": row[12],
            "bathrooms": row[13],
            "host_name": row[14],
            "host_image": row[15],
            "host_rating": row[16],
            "is_superhost": bool(row[17]),
            "instant_book": bool(row[18]),
            "house_rules": house_rules,
            "cancellation_policy": row[20],
            "check_in_time": row[21],
            "check_out_time": row[22],
            "latitude": row[23],
            "longitude": row[24]
        })

    return jsonify({"hotels": hotels})

# ---------- BOOKINGS ----------
@app.route("/book", methods=["POST"])
def book():
    # Verify JWT token
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"message": "Authentication required"}), 401
    
    token = auth_header.split(' ')[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload['user_id']
    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 401

    data = request.json
    hotel_id = data.get("hotel_id")
    check_in_date = data.get("check_in_date")
    check_out_date = data.get("check_out_date")
    guests = data.get("guests", 1)

    if not all([hotel_id, check_in_date]):
        return jsonify({"message": "Missing required fields"}), 400

    from datetime import datetime, timedelta
    check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
    if check_out_date:
        check_out = datetime.strptime(check_out_date, "%Y-%m-%d")
        if check_out <= check_in:
            return jsonify({"message": "Check-out must be after check-in"}), 400
    else:
        check_out = check_in + timedelta(days=1)
        check_out_date = check_out.strftime("%Y-%m-%d")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Get hotel details
    cursor.execute("SELECT name, price, rooms_available FROM hotels WHERE id = ?", (hotel_id,))
    hotel = cursor.fetchone()
    if not hotel:
        conn.close()
        return jsonify({"message": "Hotel not found"}), 404

    hotel_name, price_per_night, available_rooms = hotel

    if available_rooms <= 0:
        conn.close()
        return jsonify({"message": "No rooms available"}), 400

    nights = max((check_out - check_in).days, 1)
    total_price = price_per_night * nights

    # Create booking
    cursor.execute("""
        INSERT INTO bookings (user_id, hotel_id, check_in_date, check_out_date, guests, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, 'confirmed')
    """, (user_id, hotel_id, check_in_date, check_out_date, guests, total_price))

    # Update room availability
    cursor.execute("UPDATE hotels SET rooms_available = rooms_available - 1 WHERE id = ?", (hotel_id,))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Booking confirmed successfully!",
        "booking_details": {
            "hotel": hotel_name,
            "check_in": check_in_date,
            "check_out": check_out_date,
            "guests": guests,
            "total_price": f"${total_price}",
            "nights": 1
        }
    })

@app.route("/booking-history", methods=["GET"])
def booking_history():
    # Verify JWT token
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"message": "Authentication required"}), 401
    
    token = auth_header.split(' ')[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload['user_id']
    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 401

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    # Get booking history
    cursor.execute("""
        SELECT b.id, h.name, h.image, b.check_in_date, b.check_out_date, b.guests, b.total_price, b.status, b.created_at
        FROM bookings b
        JOIN hotels h ON b.hotel_id = h.id
        WHERE b.user_id = ?
        ORDER BY b.created_at DESC
    """, (user_id,))

    bookings = []
    for row in cursor.fetchall():
        bookings.append({
            "id": row[0],
            "hotel_name": row[1],
            "hotel_image": row[2],
            "check_in_date": row[3],
            "check_out_date": row[4],
            "guests": row[5],
            "total_price": f"${row[6]}",
            "status": row[7],
            "created_at": row[8]
        })

    conn.close()
    return jsonify({"bookings": bookings})

# ---------- REVIEWS ----------
@app.route("/reviews/<int:hotel_id>", methods=["GET"])
def get_reviews(hotel_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT r.rating, r.comment, r.created_at, u.username
        FROM reviews r
        JOIN users u ON r.user_id = u.id
        WHERE r.hotel_id = ?
        ORDER BY r.created_at DESC
    """, (hotel_id,))

    reviews = []
    for row in cursor.fetchall():
        reviews.append({
            "rating": row[0],
            "comment": row[1],
            "created_at": row[2],
            "username": row[3]
        })

    conn.close()
    return jsonify({"reviews": reviews})

@app.route("/reviews", methods=["POST"])
def add_review():
    data = request.json
    username = data.get("username")
    hotel_id = data.get("hotel_id")
    rating = data.get("rating")
    comment = data.get("comment", "")

    if not all([username, hotel_id, rating]):
        return jsonify({"message": "Missing required fields"}), 400

    if not (1 <= rating <= 5):
        return jsonify({"message": "Rating must be between 1 and 5"}), 400

    conn = get_db()
    cursor = conn.cursor()

    # Get user ID
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return jsonify({"message": "User not found"}), 404

    user_id = user[0]

    # Check if user already reviewed this hotel
    cursor.execute("SELECT id FROM reviews WHERE user_id = ? AND hotel_id = ?", (user_id, hotel_id))
    existing_review = cursor.fetchone()

    if existing_review:
        # Update existing review
        cursor.execute(
            "UPDATE reviews SET rating = ?, comment = ? WHERE user_id = ? AND hotel_id = ?",
            (rating, comment, user_id, hotel_id)
        )
    else:
        # Add new review
        cursor.execute(
            "INSERT INTO reviews (user_id, hotel_id, rating, comment) VALUES (?, ?, ?, ?)",
            (user_id, hotel_id, rating, comment)
        )

    # Update hotel average rating
    cursor.execute("""
        UPDATE hotels
        SET rating = (SELECT AVG(rating) FROM reviews WHERE hotel_id = ?)
        WHERE id = ?
    """, (hotel_id, hotel_id))

    conn.commit()
    conn.close()

    return jsonify({"message": "Review submitted successfully"})

# ---------- FAVORITES ----------
@app.route("/favorites", methods=["GET"])
def get_favorites():
    username = request.args.get("username")
    if not username:
        return jsonify({"message": "Username required"}), 400

    conn = get_db()
    cursor = conn.cursor()

    # Get user ID
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return jsonify({"message": "User not found"}), 404

    user_id = user[0]

    # Get favorites
    cursor.execute("""
        SELECT h.id, h.name, h.price, h.rating, h.image, h.location, f.created_at
        FROM favorites f
        JOIN hotels h ON f.hotel_id = h.id
        WHERE f.user_id = ?
        ORDER BY f.created_at DESC
    """, (user_id,))

    favorites = []
    for row in cursor.fetchall():
        favorites.append({
            "id": row[0],
            "name": row[1],
            "price": f"₹{row[2]}",
            "rating": row[3],
            "image": row[4],
            "location": row[5],
            "added_at": row[6]
        })

    conn.close()
    return jsonify({"favorites": favorites})

@app.route("/favorites", methods=["POST"])
def toggle_favorite():
    data = request.json
    username = data.get("username")
    hotel_id = data.get("hotel_id")

    if not all([username, hotel_id]):
        return jsonify({"message": "Username and hotel_id required"}), 400

    conn = get_db()
    cursor = conn.cursor()

    # Get user ID
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return jsonify({"message": "User not found"}), 404

    user_id = user[0]

    # Check if already favorited
    cursor.execute("SELECT id FROM favorites WHERE user_id = ? AND hotel_id = ?", (user_id, hotel_id))
    existing = cursor.fetchone()

    if existing:
        # Remove from favorites
        cursor.execute("DELETE FROM favorites WHERE user_id = ? AND hotel_id = ?", (user_id, hotel_id))
        message = "Removed from favorites"
    else:
        # Add to favorites
        cursor.execute("INSERT INTO favorites (user_id, hotel_id) VALUES (?, ?)", (user_id, hotel_id))
        message = "Added to favorites"

    conn.commit()
    conn.close()

    return jsonify({"message": message})

# ---------- HOTEL DETAILS ----------
@app.route("/hotel/<int:hotel_id>", methods=["GET"])
def get_hotel_details(hotel_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, name, price, rating, mood, image, location, description, amenities, rooms_available,
               property_type, room_type, max_guests, bedrooms, bathrooms, host_name, host_image,
               host_rating, is_superhost, instant_book, house_rules, cancellation_policy,
               check_in_time, check_out_time
        FROM hotels WHERE id = ?
    """, (hotel_id,))

    hotel = cursor.fetchone()
    if not hotel:
        conn.close()
        return jsonify({"message": "Hotel not found"}), 404

    # Get reviews
    cursor.execute("""
        SELECT r.rating, r.comment, r.created_at, u.username
        FROM reviews r
        JOIN users u ON r.user_id = u.id
        WHERE r.hotel_id = ?
        ORDER BY r.created_at DESC
        LIMIT 5
    """, (hotel_id,))

    reviews = []
    for row in cursor.fetchall():
        reviews.append({
            "rating": row[0],
            "comment": row[1],
            "created_at": row[2],
            "username": row[3]
        })

    conn.close()

    try:
        amenities = json.loads(hotel[8]) if hotel[8] else []
    except (json.JSONDecodeError, TypeError):
        amenities = [item.strip() for item in hotel[8].split(',')] if hotel[8] else []

    try:
        house_rules = json.loads(hotel[20]) if hotel[20] else []
    except (json.JSONDecodeError, TypeError):
        house_rules = [item.strip() for item in hotel[20].split(',')] if hotel[20] else []

    return jsonify({
        "hotel": {
            "id": hotel[0],
            "name": hotel[1],
            "price": hotel[2],
            "rating": hotel[3],
            "mood": hotel[4],
            "image": hotel[5],
            "location": hotel[6],
            "description": hotel[7],
            "amenities": amenities,
            "rooms_available": hotel[9],
            "property_type": hotel[10],
            "room_type": hotel[11],
            "max_guests": hotel[12],
            "bedrooms": hotel[13],
            "bathrooms": hotel[14],
            "host_name": hotel[15],
            "host_image": hotel[16],
            "host_rating": hotel[17],
            "is_superhost": bool(hotel[18]),
            "instant_book": bool(hotel[19]),
            "house_rules": house_rules,
            "cancellation_policy": hotel[21],
            "check_in_time": hotel[22],
            "check_out_time": hotel[23]
        },
        "reviews": reviews
    })

# ---------- SEARCH FILTERS ----------
@app.route("/filters", methods=["GET"])
def get_filters():
    conn = get_db()
    cursor = conn.cursor()

    # Get unique locations
    cursor.execute("SELECT DISTINCT location FROM hotels WHERE location IS NOT NULL ORDER BY location")
    locations = [row[0] for row in cursor.fetchall()]

    # Get all unique amenities
    cursor.execute("SELECT amenities FROM hotels WHERE amenities IS NOT NULL")
    all_amenities = set()
    for row in cursor.fetchall():
        try:
            amenities_list = eval(row[0])  # Convert string to list
            all_amenities.update(amenities_list)
        except:
            pass

    amenities = sorted(list(all_amenities))

    conn.close()

    return jsonify({
        "locations": locations,
        "amenities": amenities,
        "moods": ["work", "family", "romantic", "adventure"]
    })

    return jsonify({
        "locations": locations,
        "amenities": amenities,
        "moods": ["work", "family", "romantic", "adventure"]
    })

# ---------- USER PROFILE ----------
@app.route("/profile", methods=["GET"])
def get_profile():
    username = request.args.get("username")
    if not username:
        return jsonify({"message": "Username required"}), 400

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT id, username, email, full_name, phone, created_at FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    if not user:
        conn.close()
        return jsonify({"message": "User not found"}), 404

    # Get booking count
    cursor.execute("SELECT COUNT(*) FROM bookings WHERE user_id = ?", (user[0],))
    booking_count = cursor.fetchone()[0]

    # Get favorite count
    cursor.execute("SELECT COUNT(*) FROM favorites WHERE user_id = ?", (user[0],))
    favorite_count = cursor.fetchone()[0]

    # Get review count
    cursor.execute("SELECT COUNT(*) FROM reviews WHERE user_id = ?", (user[0],))
    review_count = cursor.fetchone()[0]

    conn.close()

    return jsonify({
        "profile": {
            "id": user[0],
            "username": user[1],
            "email": user[2],
            "full_name": user[3],
            "phone": user[4],
            "joined_date": user[5],
            "stats": {
                "total_bookings": booking_count,
                "favorite_hotels": favorite_count,
                "reviews_written": review_count
            }
        }
    })

# ---------- ADMIN ----------
@app.route("/stats", methods=["GET"])
def stats():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM hotels")
    total_hotels = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(rating) FROM hotels")
    avg_rating = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bookings")
    total_bookings = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM reviews")
    total_reviews = cursor.fetchone()[0]

    # Recent bookings (last 30 days)
    cursor.execute("""
        SELECT COUNT(*) FROM bookings
        WHERE created_at >= date('now', '-30 days')
    """)
    recent_bookings = cursor.fetchone()[0]

    # Total revenue
    cursor.execute("SELECT SUM(total_price) FROM bookings")
    total_revenue = cursor.fetchone()[0] or 0

    conn.close()

    return jsonify({
        "total_hotels": total_hotels,
        "avg_rating": round(avg_rating, 1),
        "total_users": total_users,
        "total_bookings": total_bookings,
        "total_reviews": total_reviews,
        "recent_bookings": recent_bookings,
        "total_revenue": f"₹{total_revenue}"
    })
# ---------- PREFERENCES ----------
@app.route("/preferences", methods=["GET"])
@jwt_required()
def get_preferences():
    current_user = get_jwt_identity()
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute("SELECT preferences FROM users WHERE username = ?", (current_user,))
    result = cursor.fetchone()
    conn.close()
    
    if result and result[0]:
        try:
            preferences = json.loads(result[0])
            return jsonify({"preferences": preferences})
        except:
            return jsonify({"preferences": {}})
    
    return jsonify({"preferences": {}})

@app.route("/preferences", methods=["POST"])
@jwt_required()
def save_preferences():
    current_user = get_jwt_identity()
    data = request.json
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    preferences_json = json.dumps(data)
    cursor.execute("UPDATE users SET preferences = ? WHERE username = ?", (preferences_json, current_user))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Preferences saved successfully"})
# ---------- RUN ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

import psycopg2
from faker import Faker
import random
from datetime import datetime, timedelta

# Initialize Faker
fake = Faker()

# Database connection parameters
DB_PARAMS = {
    'host': 'localhost',
    'port': 5432,
    'database': 'oltp_db',
    'user': 'postgres',
    'password': 'postgres'
}

# Realistic property data
PROPERTIES = [
    {'id': 1, 'name': 'Sunset Villa', 'rooms': ['Standard', 'Deluxe', 'Suite']},
    {'id': 2, 'name': 'Ocean View Resort', 'rooms': ['Standard', 'Ocean View', 'Penthouse']},
    {'id': 3, 'name': 'Mountain Lodge', 'rooms': ['Cabin', 'Suite', 'Family Room']},
    {'id': 4, 'name': 'City Center Hotel', 'rooms': ['Standard', 'Deluxe', 'Business Suite']},
    {'id': 5, 'name': 'Beachfront Paradise', 'rooms': ['Beach View', 'Deluxe', 'Villa']},
]

BOOKING_STATUSES = ['pending', 'confirmed', 'checked_in', 'checked_out', 'cancelled']
PAYMENT_STATUSES = ['unpaid', 'paid', 'refunded', 'partially_paid']
PAYMENT_METHODS = ['credit_card', 'debit_card', 'paypal', 'bank_transfer', None]

def generate_bookings(num_bookings=50):
    """Generate test booking data"""
    bookings = []
    
    for booking_id in range(1, num_bookings + 1):
        # Random property
        property = random.choice(PROPERTIES)
        
        # Generate dates (bookings mostly in near future)
        days_from_now = random.randint(-10, 60)  # Some past, mostly future
        check_in = datetime.now().date() + timedelta(days=days_from_now)
        nights = random.randint(1, 14)
        check_out = check_in + timedelta(days=nights)
        
        # Price calculation (simple)
        base_price_per_night = random.randint(100, 300)
        total_amount = base_price_per_night * nights
        
        # Guest info
        guest_name = fake.name()
        
        # Status logic (realistic distribution)
        if days_from_now < -5:  # Past bookings
            booking_status = random.choice(['checked_out', 'cancelled'])
            payment_status = 'paid' if booking_status == 'checked_out' else random.choice(['refunded', 'paid'])
        elif days_from_now < 0:  # Recent past
            booking_status = random.choice(['checked_in', 'checked_out'])
            payment_status = 'paid'
        elif days_from_now < 7:  # Near future
            booking_status = random.choice(['confirmed', 'confirmed', 'pending'])
            payment_status = random.choice(['paid', 'paid', 'unpaid'])
        else:  # Far future
            booking_status = random.choice(['pending', 'confirmed'])
            payment_status = random.choice(['unpaid', 'paid', 'partially_paid'])
        
        payment_method = random.choice(PAYMENT_METHODS) if payment_status == 'paid' else None
        
        booking = {
            'booking_id': booking_id,
            'guest_name': guest_name,
            'guest_email': f"{guest_name.lower().replace(' ', '.')}@email.com",
            'guest_phone': fake.phone_number()[:20],
            'property_id': property['id'],
            'property_name': property['name'],
            'room_type': random.choice(property['rooms']),
            'check_in_date': check_in,
            'check_out_date': check_out,
            'number_of_guests': random.randint(1, 6),
            'number_of_nights': nights,
            'total_amount': total_amount,
            'booking_status': booking_status,
            'payment_status': payment_status,
            'payment_method': payment_method,
            'special_requests': fake.sentence() if random.random() > 0.7 else None,
            'booked_at': check_in - timedelta(days=random.randint(5, 30))
        }
        bookings.append(booking)
    
    return bookings

def insert_bookings(bookings):
    """Insert bookings into PostgreSQL"""
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()
        
        # Clear existing data (optional)
        print("Clearing existing data...")
        cursor.execute("""TRUNCATE TABLE booking RESTART IDENTITY CASCADE;""")
        # Insert bookings
        print(f"Inserting {len(bookings)} bookings...")
        
        insert_query = """
            INSERT INTO "booking" 
            (booking_id, guest_name, guest_email, guest_phone, property_id, property_name, room_type, check_in_date, check_out_date, number_of_guests, number_of_nights, total_amount, booking_status, payment_status, payment_method, special_requests, booked_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        for booking in bookings:
            cursor.execute(insert_query, (
                booking['booking_id'],
                booking['guest_name'],
                booking['guest_email'],
                booking['guest_phone'],
                booking['property_id'],
                booking['property_name'],
                booking['room_type'],
                booking['check_in_date'],
                booking['check_out_date'],
                booking['number_of_guests'],
                booking['number_of_nights'],
                booking['total_amount'],
                booking['booking_status'],
                booking['payment_status'],
                booking['payment_method'],
                booking['special_requests'],
                booking['booked_at']
            ))
        conn.commit()
        print(f"✅ Successfully inserted {len(bookings)} bookings!")

        # Display sample
        cursor.execute('SELECT booking_id, guest_name, guest_email, guest_phone, property_id, property_name, room_type, check_in_date, check_out_date, number_of_guests, number_of_nights, total_amount, booking_status, payment_status, payment_method, special_requests, booked_at FROM "booking" LIMIT 10')
        print("\n📊 Sample data:")
        for row in cursor.fetchall():
            print(f"  ID: {row[0]}, Guest: {row[1]}, Email: {row[2]}, Phone: {row[3]}, Property ID: {row[4]}, Property Name: {row[5]}, Room Type: {row[6]}, Check-in: {row[7]}, Check-out: {row[8]}, Number of Guests: {row[9]}, Nights: {row[10]}, Total: {row[11]}, Booking Status: {row[12]}, Payment Status: {row[13]}, Payment Method: {row[14]}, Special Requests: {row[15]}, Booked At: {row[16]}")

        # Close connection
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if conn:
            conn.rollback()


def update_sample_booking():
    """Update some bookings to test CDC"""
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cursor = conn.cursor()

        print("\n🔄 Updating sample bookings for CDC testing...")
        
        # Update booking_1: Change city
        cursor.execute("""
            UPDATE "booking" 
            SET number_of_guests = 70,
                special_requests = 'need extra beds.'
            WHERE booking_id = 1
        """)
        
        # Update booking_5: Change status
        cursor.execute("""
            UPDATE "booking" 
            SET guest_email = 'REALemail@example.com',
                    special_requests = 'arrange for airport pickup.'
            WHERE booking_id = 5
        """)
        
        # Update booking_10: Change full name and city
        cursor.execute("""
            UPDATE "booking" 
            SET booking_status = 'pending',
                room_type = 'Super Deluxe'
            WHERE booking_id = 10
        """)
        
        conn.commit()
        print("✅ Updated bookings 1, 5, and 10")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🚀 Generating test data for user table\n")
    
    # # Generate 50 users
    bookings_data = generate_bookings(50)
    insert_bookings(bookings_data)
    # # print(bookings_data[0])  # Print first booking for verification
    
    # # # Insert into database
    # update_sample_booking()
    # Optionally update some users (comment out if you want to do this manually)
    # update_sample_booking()
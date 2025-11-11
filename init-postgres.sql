CREATE TABLE IF NOT EXISTS booking (
    booking_id SMALLINT PRIMARY KEY,
    guest_name VARCHAR(255) NOT NULL,
    guest_email VARCHAR(255) NOT NULL,
    guest_phone VARCHAR(20),
    property_id INT NOT NULL,
    property_name VARCHAR(255) NOT NULL,
    room_type VARCHAR(100),
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    number_of_guests INT NOT NULL,
    number_of_nights INT NOT NULL,
    total_amount DECIMAL(10) NOT NULL,
    booking_status VARCHAR(50),
    payment_status VARCHAR(50),
    payment_method VARCHAR(50),
    special_requests TEXT,
    booked_at TIMESTAMP
);


CREATE INDEX idx_booking_id ON booking(booking_id);

ALTER TABLE booking REPLICA IDENTITY FULL;
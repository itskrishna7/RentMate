-- Add the payment-confirmed booking state without dropping existing data.
USE rentmate;

ALTER TABLE bookings
    MODIFY status ENUM(
        'pending', 'approved', 'paid', 'rejected', 'cancelled', 'active', 'completed'
    ) NOT NULL DEFAULT 'pending';

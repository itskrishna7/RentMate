from uuid import uuid4

from db import get_connection


def complete_simulated_payment(booking_id: int, renter_id: int) -> None:
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            connection.start_transaction()
            cursor.execute(
                """
                SELECT total_amount, status
                FROM bookings
                WHERE booking_id = %s AND renter_id = %s
                FOR UPDATE
                """,
                (booking_id, renter_id),
            )
            booking = cursor.fetchone()
            if not booking:
                raise ValueError("Booking was not found for this renter.")
            if booking["status"] != "approved":
                raise ValueError("Only owner-approved bookings can be paid.")

            payment_cursor = connection.cursor()
            try:
                payment_cursor.execute("SET @rentmate_actor_id = %s", (renter_id,))
                payment_cursor.execute(
                    """
                    INSERT INTO payments
                        (booking_id, amount, payment_method, payment_status,
                         transaction_reference, paid_at)
                    VALUES (%s, %s, 'simulation', 'completed', %s, NOW())
                    """,
                    (booking_id, booking["total_amount"], f"SIM-{uuid4().hex}"),
                )
            finally:
                payment_cursor.close()
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()

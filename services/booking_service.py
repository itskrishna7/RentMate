from datetime import date

from db import get_connection


def create_booking(
    renter_id: int,
    equipment_id: int,
    start_date: date,
    end_date: date,
) -> int:
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            result = cursor.callproc(
                "sp_book_equipment",
                [renter_id, equipment_id, start_date, end_date, None],
            )
            return int(result[4])
        finally:
            cursor.close()

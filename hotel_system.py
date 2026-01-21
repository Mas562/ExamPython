class Room:
    def __init__(self, number: str, room_type: str, price: float):
        self.number = number
        self.type = room_type
        self.price = price
        self.status = "available"

    def __str__(self):
        status_ru = {
            "available": "свободен",
            "booked": "забронирован",
            "occupied": "занят"
        }
        return f"Номер {self.number} ({self.type}) - {status_ru.get(self.status, self.status)}"

class Guest:
    def __init__(self, passport: str, name: str, phone: str):
        self.passport = passport
        self.name = name
        self.phone = phone
        self.bookings = []

    def __str__(self):
        return f"{self.name} (паспорт: {self.passport})"

class Booking:
    def __init__(self, booking_id: str, guest: Guest, room: Room, nights: int):
        self.id = booking_id
        self.guest = guest
        self.room = room
        self.nights = nights
        self.status = "confirmed"
        self.total_price = room.price * nights

    def __str__(self):
        status_ru = {
            "confirmed": "подтверждено",
            "cancelled": "отменено",
            "checked_in": "заселен",
            "checked_out": "выселен"
        }
        return f"Бронирование #{self.id}: {self.guest.name} -> Номер {self.room.number} ({self.nights} ночей) - {status_ru.get(self.status, self.status)}"

class Hotel:
    def __init__(self, name: str):
        self.name = name
        self.rooms = {}
        self.guests = {}
        self.bookings = {}
        self.next_booking_id = 1

    def add_room(self, room: Room):
        if room.number in self.rooms:
            return False
        self.rooms[room.number] = room
        return True

    def remove_room(self, number: str):
        if number not in self.rooms:
            return False
        room = self.rooms[number]
        if room.status != "available":
            return False
        del self.rooms[number]
        return True

    def register_guest(self, guest: Guest):
        if guest.passport in self.guests:
            return False
        self.guests[guest.passport] = guest
        return True

    def unregister_guest(self, passport: str):
        if passport not in self.guests:
            return False
        guest = self.guests[passport]
        if guest.bookings:
            return False
        del self.guests[passport]
        return True

    def create_booking(self, guest_passport: str, room_number: str, nights: int):
        if guest_passport not in self.guests:
            return None
        if room_number not in self.rooms:
            return None
        room = self.rooms[room_number]
        if room.status != "available":
            return None
        guest = self.guests[guest_passport]
        booking_id = f"B{self.next_booking_id:03d}"
        self.next_booking_id += 1
        booking = Booking(booking_id, guest, room, nights)
        self.bookings[booking_id] = booking
        room.status = "booked"
        guest.bookings.append(booking_id)
        return booking_id

    def cancel_booking(self, booking_id: str):
        if booking_id not in self.bookings:
            return False
        booking = self.bookings[booking_id]
        if booking.status == "cancelled":
            return False
        booking.status = "cancelled"
        booking.room.status = "available"
        if booking_id in booking.guest.bookings:
            booking.guest.bookings.remove(booking_id)
        return True

    def restore_booking(self, booking_id: str, prev_status: str):
        if booking_id not in self.bookings:
            return False
        booking = self.bookings[booking_id]
        booking.status = prev_status
        if prev_status == "confirmed":
            booking.room.status = "booked"
        elif prev_status == "checked_in":
            booking.room.status = "occupied"
        else:
            booking.room.status = "available"
        if booking_id not in booking.guest.bookings:
            booking.guest.bookings.append(booking_id)
        return True

    def check_in(self, booking_id: str):
        if booking_id not in self.bookings:
            return False
        booking = self.bookings[booking_id]
        if booking.status != "confirmed":
            return False
        booking.status = "checked_in"
        booking.room.status = "occupied"
        return True

    def undo_check_in(self, booking_id: str, prev_status: str):
        if booking_id not in self.bookings:
            return False
        booking = self.bookings[booking_id]
        booking.status = prev_status
        if prev_status == "confirmed":
            booking.room.status = "booked"
        else:
            booking.room.status = "available"
        return True

    def check_out(self, booking_id: str):
        if booking_id not in self.bookings:
            return False
        booking = self.bookings[booking_id]
        if booking.status != "checked_in":
            return False
        booking.status = "checked_out"
        booking.room.status = "available"
        if booking_id in booking.guest.bookings:
            booking.guest.bookings.remove(booking_id)
        return True

    def undo_check_out(self, booking_id: str, prev_status: str):
        if booking_id not in self.bookings:
            return False
        booking = self.bookings[booking_id]
        booking.status = prev_status
        booking.room.status = "occupied"
        if booking_id not in booking.guest.bookings:
            booking.guest.bookings.append(booking_id)
        return True

    def show_status(self):
        print(f"\n=== {self.name} ===")
        print(f"Номера: {len(self.rooms)} | Гости: {len(self.guests)} | Бронирования: {len(self.bookings)}")
        print("\nСписок номеров:")
        for room in self.rooms.values():
            print(f"  {room}")
        if self.guests:
            print("\nЗарегистрированные гости:")
            for guest in self.guests.values():
                print(f"  {guest}")
        if self.bookings:
            print("\nБронирования:")
            for booking in self.bookings.values():
                print(f"  {booking}")
        print("=" * 50)
        return True

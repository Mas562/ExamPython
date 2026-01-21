from abc import ABC, abstractmethod
from hotel_system import Room, Guest, Hotel

class Command(ABC):
    @abstractmethod
    def execute(self, hotel):
        pass

    @abstractmethod
    def undo(self, hotel):
        pass

class AddRoom(Command):
    def __init__(self, number, room_type, price):
        self.number = number
        self.type = room_type
        self.price = price
        self.added = False

    def execute(self, hotel):
        from hotel_system import Room
        room = Room(self.number, self.type, self.price)
        self.added = hotel.add_room(room)
        if self.added:
            print(f"✓ Добавлен номер {self.number}")
            return True
        print(f"✗ Номер {self.number} уже есть")
        return False

    def undo(self, hotel):
        if self.added:
            ok = hotel.remove_room(self.number)
            if ok:
                print(f"✓ Удалён номер {self.number}")
                return True
        print(f"✗ Не удалось удалить номер {self.number}")
        return False

class RegisterGuest(Command):
    def __init__(self, passport, name, phone):
        self.passport = passport
        self.name = name
        self.phone = phone
        self.registered = False

    def execute(self, hotel):
        from hotel_system import Guest
        guest = Guest(self.passport, self.name, self.phone)
        self.registered = hotel.register_guest(guest)
        if self.registered:
            print(f"✓ Зарегистрирован {self.name}")
            return True
        print(f"✗ Гость с паспортом {self.passport} уже есть")
        return False

    def undo(self, hotel):
        if self.registered:
            ok = hotel.unregister_guest(self.passport)
            if ok:
                print(f"✓ Удалён гость {self.name}")
                return True
        print(f"✗ Не удалось удалить гостя {self.name}")
        return False

class CreateBooking(Command):
    def __init__(self, guest_passport, room_number, nights):
        self.guest_passport = guest_passport
        self.room_number = room_number
        self.nights = nights
        self.booking_id = None

    def execute(self, hotel):
        self.booking_id = hotel.create_booking(self.guest_passport, self.room_number, self.nights)
        if self.booking_id:
            print(f"✓ Бронирование {self.booking_id} создано")
            return True
        print("✗ Не удалось создать бронирование")
        return False

    def undo(self, hotel):
        if self.booking_id:
            ok = hotel.cancel_booking(self.booking_id)
            if ok:
                print(f"✓ Отменено бронирование {self.booking_id}")
                return True
        return False

class CancelBooking(Command):
    def __init__(self, booking_id):
        self.booking_id = booking_id
        self.cancelled = False
        self.prev_status = None

    def execute(self, hotel):
        if self.booking_id not in hotel.bookings:
            print("✗ Бронирование не найдено")
            return False
        self.prev_status = hotel.bookings[self.booking_id].status
        self.cancelled = hotel.cancel_booking(self.booking_id)
        if self.cancelled:
            print(f"✓ Отменено {self.booking_id}")
            return True
        print("✗ Не удалось отменить")
        return False

    def undo(self, hotel):
        if self.cancelled:
            ok = hotel.restore_booking(self.booking_id, self.prev_status)
            if ok:
                print(f"✓ Восстановлено {self.booking_id}")
                return True
        return False

class CheckIn(Command):
    def __init__(self, booking_id):
        self.booking_id = booking_id
        self.prev_status = None
        self.done = False

    def execute(self, hotel):
        if self.booking_id not in hotel.bookings:
            print("✗ Бронирование не найдено")
            return False
        self.prev_status = hotel.bookings[self.booking_id].status
        self.done = hotel.check_in(self.booking_id)
        if self.done:
            print(f"✓ Заселение {self.booking_id}")
            return True
        print("✗ Не удалось заселить")
        return False

    def undo(self, hotel):
        if self.done:
            ok = hotel.undo_check_in(self.booking_id, self.prev_status)
            if ok:
                print(f"✓ Отмена заселения {self.booking_id}")
                return True
        return False

class CheckOut(Command):
    def __init__(self, booking_id):
        self.booking_id = booking_id
        self.prev_status = None
        self.done = False

    def execute(self, hotel):
        if self.booking_id not in hotel.bookings:
            print("✗ Бронирование не найдено")
            return False
        self.prev_status = hotel.bookings[self.booking_id].status
        self.done = hotel.check_out(self.booking_id)
        if self.done:
            print(f"✓ Выселение {self.booking_id}")
            return True
        print("✗ Не удалось выселить")
        return False

    def undo(self, hotel):
        if self.done:
            ok = hotel.undo_check_out(self.booking_id, self.prev_status)
            if ok:
                print(f"✓ Отмена выселения {self.booking_id}")
                return True
        return False

class History:
    def __init__(self):
        self.cmds = []

    def execute(self, cmd, hotel):
        if cmd.execute(hotel):
            self.cmds.append(cmd)
            return True
        return False

    def undo(self, hotel):
        if not self.cmds:
            print("✗ Нет команд для отмены")
            return False
        last = self.cmds.pop()
        if last.undo(hotel):
            print(f"✓ Отменена команда {last.__class__.__name__}")
            return True
        print("✗ Не удалось отменить команду")
        return False

def main():
    from hotel_system import Hotel
    hotel = Hotel("Гранд Отель")
    history = History()

    history.execute(AddRoom("101", "Одноместный", 100), hotel)
    history.execute(AddRoom("102", "Двуместный", 150), hotel)
    history.execute(AddRoom("201", "Люкс", 250), hotel)

    history.execute(RegisterGuest("AB123456", "Иван Петров", "555-0101"), hotel)
    history.execute(RegisterGuest("CD789012", "Анна Смирнова", "555-0202"), hotel)

    print("\nНачальное состояние:")
    hotel.show_status()

def print_menu():
    print("\n" + "=" * 50)
    print("СИСТЕМА БРОНИРОВАНИЯ ОТЕЛЯ")
    print("=" * 50)
    print("1. Показать статус отеля")
    print("2. Добавить номер")
    print("3. Зарегистрировать гостя")
    print("4. Создать бронирование")
    print("5. Отменить бронирование")
    print("6. Заселить гостя")
    print("7. Выселить гостя")
    print("8. Отменить последнюю команду")
    print("0. Выход")
    print("-" * 50)

def main():
    print("=== Система бронирования отеля ===")

    hotel = Hotel("Гранд Отель")
    history = History()

    hotel.add_room(Room("101", "Одноместный", 100))
    hotel.add_room(Room("102", "Двуместный", 150))
    hotel.add_room(Room("201", "Люкс", 250))

    hotel.register_guest(Guest("AB123456", "Иван Петров", "555-0101"))
    hotel.register_guest(Guest("CD789012", "Анна Смирнова", "555-0202"))

    print("\nНачальное состояние отеля:")
    hotel.show_status()

    while True:
        print_menu()

        try:
            choice = input("\nВыберите действие: ").strip()

            if choice == "0":
                print("Выход из системы...")
                break

            elif choice == "1":
                hotel.show_status()

            elif choice == "2":
                print("\n--- Добавление номера ---")
                number = input("Номер комнаты: ").strip()
                room_type = input("Тип (Одноместный/Двуместный/Люкс): ").strip()
                price = float(input("Цена за ночь ($): ").strip())
                history.execute(AddRoom(number, room_type, price), hotel)

            elif choice == "3":
                print("\n--- Регистрация гостя ---")
                passport = input("Номер паспорта: ").strip()
                name = input("ФИО гостя: ").strip()
                phone = input("Телефон: ").strip()
                history.execute(RegisterGuest(passport, name, phone), hotel)

            elif choice == "4":
                print("\n--- Создание бронирования ---")
                print("Доступные номера:")
                for room in hotel.rooms.values():
                    if room.status == "available":
                        print(f"  {room.number} ({room.type}) - ${room.price}/ночь")

                print("\nЗарегистрированные гости:")
                for guest in hotel.guests.values():
                    print(f"  {guest.name} (паспорт: {guest.passport})")

                passport = input("\nПаспорт гостя: ").strip()
                if passport not in hotel.guests:
                    print(f"✗ Гость с паспортом {passport} не найден")
                    continue

                room_number = input("Номер комнаты: ").strip()
                if room_number not in hotel.rooms:
                    print(f"✗ Номер {room_number} не найден")
                    continue

                room = hotel.rooms[room_number]
                if room.status != "available":
                    print(f"✗ Номер {room_number} недоступен (статус: {room.status})")
                    continue

                nights = int(input("Количество ночей: ").strip())
                if nights <= 0:
                    print("✗ Количество ночей должно быть больше 0")
                    continue

                history.execute(CreateBooking(passport, room_number, nights), hotel)

            elif choice == "5":
                print("\n--- Отмена бронирования ---")
                if not hotel.bookings:
                    print("Нет активных бронирований")
                    continue

                print("Активные бронирования:")
                for booking_id, booking in hotel.bookings.items():
                    if booking.status == "confirmed":
                        print(f"  {booking}")

                booking_id = input("\nID бронирования: ").strip()
                history.execute(CancelBooking(booking_id), hotel)

            elif choice == "6":
                print("\n--- Заселение гостя ---")
                confirmed_bookings = [
                    (bid, b) for bid, b in hotel.bookings.items()
                    if b.status == "confirmed"
                ]

                if not confirmed_bookings:
                    print("Нет бронирований для заселения")
                    continue

                print("Бронирования для заселения:")
                for booking_id, booking in confirmed_bookings:
                    print(f"  {booking}")

                booking_id = input("\nID бронирования: ").strip()
                history.execute(CheckIn(booking_id), hotel)

            elif choice == "7":
                print("\n--- Выселение гостя ---")
                checked_in_bookings = [
                    (bid, b) for bid, b in hotel.bookings.items()
                    if b.status == "checked_in"
                ]

                if not checked_in_bookings:
                    print("Нет заселенных гостей")
                    continue

                print("Заселенные гости:")
                for booking_id, booking in checked_in_bookings:
                    print(f"  {booking}")

                booking_id = input("\nID бронирования: ").strip()
                history.execute(CheckOut(booking_id), hotel)

            elif choice == "8":
                print("\n--- Отмена последней команды ---")
                history.undo(hotel)

            else:
                print("Неверный выбор. Попробуйте снова.")

        except ValueError:
            print("Ошибка ввода. Проверьте правильность данных.")
        except Exception as e:
            print(f"Произошла ошибка: {e}")


if __name__ == "__main__":
    main()



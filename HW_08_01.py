import pickle
from collections import UserDict
from datetime import datetime, timedelta

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not (value.isdigit() and len(value) == 10):
            raise ValueError("Phone must be 10 digits")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def edit_phone(self, old_phone, new_phone):
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError("Phone not found")

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones = "; ".join(p.value for p in self.phones)
        bday = f", birthday: {self.birthday.value.strftime('%d.%m.%Y')}" if self.birthday else ""
        return f"{self.name.value}: {phones}{bday}"


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        result = []

        for record in self.data.values():
            if not record.birthday:
                continue

            bday = record.birthday.value.replace(year=today.year)
            if bday < today:
                bday = bday.replace(year=today.year + 1)

            if 0 <= (bday - today).days <= 7:
                # якщо вихідний — переносимо на понеділок
                if bday.weekday() >= 5:
                    bday += timedelta(days=(7 - bday.weekday()))
                result.append(f"{record.name.value}: {bday.strftime('%d.%m.%Y')}")

        return result


def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()



def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (ValueError, IndexError, KeyError) as e:
            return str(e) if str(e) else "Error"
    return inner


@input_error
def add_contact(args, book):
    name, phone = args[0], args[1]
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
        msg = "Contact added."
    else:
        msg = "Contact updated."
    record.add_phone(phone)
    return msg


@input_error
def change_contact(args, book):
    name, old, new = args[0], args[1], args[2]
    record = book.find(name)
    if not record:
        return "Contact not found."
    record.edit_phone(old, new)
    return "Phone updated."


@input_error
def show_phone(args, book):
    record = book.find(args[0])
    if not record:
        return "Contact not found."
    return "; ".join(p.value for p in record.phones)


@input_error
def show_all(_, book):
    if not book:
        return "Address book is empty."
    return "\n".join(str(r) for r in book.values())


@input_error
def add_birthday(args, book):
    name, bday = args[0], args[1]
    record = book.find(name)
    if not record:
        return "Contact not found."
    record.add_birthday(bday)
    return "Birthday added."


@input_error
def show_birthday(args, book):
    record = book.find(args[0])
    if not record:
        return "Contact not found."
    if not record.birthday:
        return "Birthday not set."
    return record.birthday.value.strftime("%d.%m.%Y")


@input_error
def birthdays(_, book):
    upcoming = book.get_upcoming_birthdays()
    return "\n".join(upcoming) if upcoming else "No upcoming birthdays."


def main():
    book = load_data()          # завантажуємо книгу
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ").strip()
        if not user_input:
            continue

        command, *args = user_input.split()
        command = command.lower()

        if command in ("close", "exit"):
            save_data(book)     # зберігаємо книгу
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(args, book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(args, book))
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
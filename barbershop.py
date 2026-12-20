# Barbershop and Salon Appointment Manager - Milestone 3
import json
import os
from datetime import datetime

DATA_FILE = os.environ.get("BARBER_DATA", "barbershop_data.json")
MAX_LINE = 100        # most people allowed in the walk-in line
MAX_CUSTOMERS = 10000
WALK_IN_MINUTES = 30  # about how long a walk-in takes


# DATA STRUCTURE 1: linked list for the walk-in line
# each node stores a phone number, the name is looked up in the hash table
class WalkInNode:
    def __init__(self, phone):
        self.phone = phone
        self.next = None


class WalkInList:
    def __init__(self):
        self.head = None   # front of the line
        self.tail = None   # back of the line
        self.size = 0

    def add(self, phone):
        # new walk-ins go at the tail
        node = WalkInNode(phone)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def serve_next(self):
        # take the person at the head
        if self.head is None:
            return None
        phone = self.head.phone
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return phone

    def remove(self, phone):
        # search for the phone number, then link around that node
        prev, cur = None, self.head
        while cur:
            if cur.phone == phone:
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                if cur is self.tail:
                    self.tail = prev
                self.size -= 1
                return True
            prev, cur = cur, cur.next
        return False

    def to_list(self):
        # phone numbers from the front of the line to the back
        result, cur = [], self.head
        while cur:
            result.append(cur.phone)
            cur = cur.next
        return result


# DATA STRUCTURE 2: binary search tree for the appointment schedule
# sorted by time, written as HH:MM so string order matches time order
# each node stores a phone number, the name is looked up in the hash table
class SlotNode:
    def __init__(self, time, phone):
        self.time = time
        self.phone = phone
        self.left = None   # earlier times
        self.right = None  # later times


class Schedule:
    def __init__(self):
        self.root = None

    def search(self, time):
        # returns the node for this time, or None if the slot is free
        node = self.root
        while node:
            if time == node.time:
                return node
            node = node.left if time < node.time else node.right
        return None

    def insert(self, time, phone):
        # no double-booking
        if self.search(time):
            return False
        self.root = self._insert(self.root, time, phone)
        return True

    def _insert(self, node, time, phone):
        if node is None:
            return SlotNode(time, phone)
        if time < node.time:
            node.left = self._insert(node.left, time, phone)
        else:
            node.right = self._insert(node.right, time, phone)
        return node

    def delete(self, time):
        if not self.search(time):
            return False
        self.root = self._delete(self.root, time)
        return True

    def _delete(self, node, time):
        if time < node.time:
            node.left = self._delete(node.left, time)
        elif time > node.time:
            node.right = self._delete(node.right, time)
        else:
            # zero or one child
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            # two children: copy the smallest node on the right, then delete it
            nxt = node.right
            while nxt.left:
                nxt = nxt.left
            node.time, node.phone = nxt.time, nxt.phone
            node.right = self._delete(node.right, nxt.time)
        return node

    def next_after(self, time):
        # earliest appointment after the given time
        node, best = self.root, None
        while node:
            if node.time > time:
                best = node
                node = node.left
            else:
                node = node.right
        return best

    def to_list(self):
        # in-order: (time, phone) pairs from earliest to latest
        result = []
        self._in_order(self.root, result)
        return result

    def _in_order(self, node, result):
        if node:
            self._in_order(node.left, result)
            result.append((node.time, node.phone))
            self._in_order(node.right, result)

    def height(self):
        return self._height(self.root)

    def _height(self, node):
        if node is None:
            return 0
        return 1 + max(self._height(node.left), self._height(node.right))


# DATA STRUCTURE 3: hash table for customers, keyed by phone number
# collisions are handled with chaining (each bucket is a list)
class Customer:
    def __init__(self, phone, name):
        self.phone = phone
        self.name = name
        self.waiting = False   # True while they are in the walk-in line


class CustomerTable:
    def __init__(self):
        self.buckets = [[] for _ in range(11)]
        self.size = 0

    def _index(self, phone):
        # phone is a string of digits
        h = 0
        for ch in phone:
            h = h * 31 + int(ch)
        return h % len(self.buckets)

    def get(self, phone):
        for c in self.buckets[self._index(phone)]:
            if c.phone == phone:
                return c
        return None

    def add(self, customer):
        # one record per phone number
        if self.get(customer.phone):
            return False
        self.buckets[self._index(customer.phone)].append(customer)
        self.size += 1
        if self.size > 0.75 * len(self.buckets):
            self._grow()
        return True

    def remove(self, phone):
        bucket = self.buckets[self._index(phone)]
        for c in bucket:
            if c.phone == phone:
                bucket.remove(c)
                self.size -= 1
                return True
        return False

    def _grow(self):
        # more buckets keeps the chains short, so everyone gets rehashed
        old = self.buckets
        self.buckets = [[] for _ in range(len(old) * 2 + 1)]
        for bucket in old:
            for c in bucket:
                self.buckets[self._index(c.phone)].append(c)

    def all_customers(self):
        return [c for bucket in self.buckets for c in bucket]

    def longest_chain(self):
        return max(len(b) for b in self.buckets)


# HELPERS: checking input
def clean_phone(text):
    # keeps the digits, drops a leading 1, needs exactly 10 digits
    digits = "".join(ch for ch in text if ch.isdigit())
    if len(digits) == 11 and digits[0] == "1":
        digits = digits[1:]
    if len(digits) == 10 and digits.isascii():
        return digits
    return None


def clean_name(text):
    name = " ".join(text.split())
    if 1 <= len(name) <= 40 and name.isprintable():
        return name
    return None


def valid_time(t):
    # HH:MM on a 15 minute mark, like 09:30
    ok = (len(t) == 5 and t[2] == ":" and t[:2].isdigit()
          and t[3:].isdigit() and t.isascii())
    return ok and int(t[:2]) < 24 and int(t[3:]) < 60 and int(t[3:]) % 15 == 0


def minutes_between(start, end):
    # both are HH:MM
    return (int(end[:2]) * 60 + int(end[3:])) - (int(start[:2]) * 60 + int(start[3:]))


# HELPERS: the three structures working together
def add_walkin(table, line, phone, name):
    # name only matters for a new customer
    c = table.get(phone)
    if c is None:
        if name is None:
            return "New customer, a name is needed."
        if table.size >= MAX_CUSTOMERS:
            return "Too many customers saved."
        c = Customer(phone, name)
        table.add(c)
    if c.waiting:
        return f"{c.name} is already in the line."
    if line.size >= MAX_LINE:
        return "The line is full."
    line.add(phone)
    c.waiting = True
    return f"Added {c.name}."


def next_appointment_message(table, schedule, now):
    # now is HH:MM, tells how long until the next appointment
    node = schedule.next_after(now)
    if node is None:
        return "No more appointments today."
    gap = minutes_between(now, node.time)
    msg = f"Next appointment: {node.time} ({table.get(node.phone).name}) in {gap} min."
    if gap < WALK_IN_MINUTES:
        msg += " That is less than a walk-in usually takes."
    return msg


# SAVING AND LOADING
def save(table, line, schedule):
    data = {
        "customers": [[c.phone, c.name] for c in table.all_customers()],
        "line": line.to_list(),
        "appointments": schedule.to_list(),
    }
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)


def load():
    # returns fresh structures, filled in from the file if there is one
    table, line, schedule = CustomerTable(), WalkInList(), Schedule()
    if not os.path.exists(DATA_FILE):
        return table, line, schedule
    try:
        with open(DATA_FILE) as f:
            data = json.load(f)
        for phone, name in data["customers"]:
            table.add(Customer(phone, name))
        for phone in data["line"]:
            line.add(phone)
            table.get(phone).waiting = True
        for time, phone in data["appointments"]:
            schedule.insert(time, phone)
    except (ValueError, KeyError, TypeError, AttributeError):
        # keep the bad file instead of writing over it
        os.replace(DATA_FILE, DATA_FILE + ".bad")
        print(f"Could not read {DATA_FILE}. Saved it as {DATA_FILE}.bad and started empty.")
        return CustomerTable(), WalkInList(), Schedule()
    return table, line, schedule


# MENU
def ask_time(prompt):
    # needs HH:MM on a 15 minute mark like 09:30, otherwise the ordering breaks
    t = input(prompt).strip()
    if not valid_time(t):
        print("Invalid time. Use HH:MM on a 15 minute mark, for example 09:30.")
        return None
    return t


def ask_phone():
    phone = clean_phone(input("Phone number: "))
    if phone is None:
        print("Invalid phone number. Use 10 digits, for example 313-555-0142.")
    return phone


def ask_name_if_new(table, phone):
    # returns (ok, name). name is None if the customer is already saved
    known = table.get(phone)
    if known:
        print(f"Customer on file: {known.name}")
        return True, None
    name = clean_name(input("New customer, name: "))
    if name is None:
        print("Invalid name. Use 1 to 40 characters.")
        return False, None
    return True, name


def main():
    table, line, schedule = load()

    while True:
        print("""
--- Barbershop & Salon Manager ---
Walk-ins
  1) Add walk-in
  2) Serve next walk-in
  3) Remove walk-in who left
  4) Show walk-in list
Appointments
  5) Book appointment
  6) Check if a time is free
  7) Find next appointment after a time
  8) Cancel appointment
  9) Reschedule appointment
 10) Show day's schedule
Customers
 11) Look up customer by phone
 12) Show data structure stats
  0) Quit""")
        choice = input("> ").strip()

        if choice == "1":
            phone = ask_phone()
            if phone:
                ok, name = ask_name_if_new(table, phone)
                if ok:
                    print(add_walkin(table, line, phone, name))
                    save(table, line, schedule)

        elif choice == "2":
            phone = line.serve_next()
            if phone is None:
                print("No walk-ins waiting.")
            else:
                c = table.get(phone)
                c.waiting = False
                print(f"Now serving {c.name}.")
                now = datetime.now().strftime("%H:%M")
                print(next_appointment_message(table, schedule, now))
                save(table, line, schedule)

        elif choice == "3":
            phone = ask_phone()
            if phone:
                c = table.get(phone)
                if c and c.waiting:
                    line.remove(phone)
                    c.waiting = False
                    print("Removed.")
                    save(table, line, schedule)
                else:
                    print("That number is not in the line.")

        elif choice == "4":
            if line.size == 0:
                print("No walk-ins waiting.")
            for i, phone in enumerate(line.to_list(), 1):
                print(f"{i}. {table.get(phone).name}")

        elif choice == "5":
            t = ask_time("Time (HH:MM): ")
            if t:
                if schedule.search(t):
                    print("That slot is already taken.")
                else:
                    phone = ask_phone()
                    if phone:
                        ok, name = ask_name_if_new(table, phone)
                        if ok:
                            if name:
                                table.add(Customer(phone, name))
                            schedule.insert(t, phone)
                            print("Booked.")
                            save(table, line, schedule)

        elif choice == "6":
            t = ask_time("Time (HH:MM): ")
            if t:
                if schedule.search(t):
                    print(f"{t} is booked.")
                else:
                    print(f"{t} is free.")

        elif choice == "7":
            t = ask_time("Time (HH:MM): ")
            if t:
                node = schedule.next_after(t)
                if node:
                    print(f"Next: {node.time} ({table.get(node.phone).name})")
                else:
                    print("No appointments after that time.")

        elif choice == "8":
            t = ask_time("Time to cancel (HH:MM): ")
            if t:
                if schedule.delete(t):
                    print("Cancelled.")
                    save(table, line, schedule)
                else:
                    print("No appointment at that time.")

        elif choice == "9":
            old = ask_time("Current time (HH:MM): ")
            if old:
                new = ask_time("New time (HH:MM): ")
                if new:
                    node = schedule.search(old)
                    if not node:
                        print("No appointment at the current time.")
                    elif schedule.search(new):
                        print("The new time is already taken.")
                    else:
                        # reschedule = delete the old slot, insert the new one
                        phone = node.phone
                        schedule.delete(old)
                        schedule.insert(new, phone)
                        print(f"Moved {table.get(phone).name} from {old} to {new}.")
                        save(table, line, schedule)

        elif choice == "10":
            appointments = schedule.to_list()
            if not appointments:
                print("No appointments booked.")
            for t, phone in appointments:
                print(f"{t}  {table.get(phone).name}")

        elif choice == "11":
            phone = ask_phone()
            if phone:
                c = table.get(phone)
                if c:
                    status = "in the walk-in line" if c.waiting else "not in the line"
                    print(f"{c.name}, {phone}, {status}")
                else:
                    print("No customer with that phone number.")

        elif choice == "12":
            print(f"Hash table: {table.size} customers, {len(table.buckets)} buckets, "
                  f"longest chain {table.longest_chain()}")
            print(f"Linked list: {line.size} waiting")
            print(f"Tree: {len(schedule.to_list())} appointments, height {schedule.height()}")

        elif choice == "0":
            break

        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()

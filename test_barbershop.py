import os
import tempfile
import unittest

import barbershop
from barbershop import (Customer, CustomerTable, Schedule, WalkInList,
                        add_walkin, clean_name, clean_phone,
                        next_appointment_message, valid_time)


class LinkedListTests(unittest.TestCase):
    def test_first_in_first_out(self):
        line = WalkInList()
        for p in ["1", "2", "3"]:
            line.add(p)
        self.assertEqual(line.serve_next(), "1")
        self.assertEqual(line.to_list(), ["2", "3"])

    def test_serving_everyone_resets_the_tail(self):
        line = WalkInList()
        line.add("1")
        line.serve_next()
        self.assertIsNone(line.serve_next())
        line.add("2")
        self.assertEqual(line.to_list(), ["2"])

    def test_remove_front_middle_and_back(self):
        line = WalkInList()
        for p in ["1", "2", "3", "4"]:
            line.add(p)
        self.assertTrue(line.remove("2"))
        self.assertTrue(line.remove("1"))
        self.assertTrue(line.remove("4"))
        self.assertFalse(line.remove("9"))
        line.add("5")
        self.assertEqual(line.to_list(), ["3", "5"])


class TreeTests(unittest.TestCase):
    def make(self, times):
        s = Schedule()
        for t in times:
            s.insert(t, "p")
        return s

    def test_in_order_and_no_double_booking(self):
        s = self.make(["14:00", "09:30", "11:15"])
        self.assertFalse(s.insert("14:00", "x"))
        self.assertEqual([t for t, p in s.to_list()], ["09:30", "11:15", "14:00"])

    def test_delete_leaf_two_children_and_root(self):
        s = self.make(["10:00", "08:00", "12:00", "07:00", "09:00", "11:00", "13:00"])
        self.assertTrue(s.delete("07:00"))
        self.assertTrue(s.delete("12:00"))
        self.assertTrue(s.delete("10:00"))
        self.assertFalse(s.delete("10:00"))
        self.assertEqual([t for t, p in s.to_list()], ["08:00", "09:00", "11:00", "13:00"])

    def test_full_day_booked_in_order(self):
        # 96 slots is the most a day can have, even in the worst order
        times = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 15, 30, 45)]
        s = self.make(times)
        self.assertEqual(len(s.to_list()), 96)
        self.assertEqual(s.height(), 96)

    def test_next_after(self):
        s = self.make(["09:30", "14:00"])
        self.assertEqual(s.next_after("10:00").time, "14:00")
        self.assertEqual(s.next_after("09:30").time, "14:00")
        self.assertIsNone(s.next_after("14:00"))


class HashTableTests(unittest.TestCase):
    def test_add_get_remove(self):
        t = CustomerTable()
        self.assertTrue(t.add(Customer("3135550142", "Lee")))
        self.assertFalse(t.add(Customer("3135550142", "Other")))
        self.assertEqual(t.get("3135550142").name, "Lee")
        self.assertTrue(t.remove("3135550142"))
        self.assertIsNone(t.get("3135550142"))
        self.assertFalse(t.remove("3135550142"))

    def test_still_finds_everyone_after_growing(self):
        t = CustomerTable()
        for i in range(500):
            t.add(Customer(f"313555{i:04d}", f"c{i}"))
        self.assertGreater(len(t.buckets), 11)
        for i in range(500):
            self.assertEqual(t.get(f"313555{i:04d}").name, f"c{i}")


class InputTests(unittest.TestCase):
    def test_phone(self):
        self.assertEqual(clean_phone("(313) 555-0142"), "3135550142")
        self.assertEqual(clean_phone("1-313-555-0142"), "3135550142")
        self.assertIsNone(clean_phone("12345"))
        self.assertIsNone(clean_phone(""))

    def test_name(self):
        self.assertEqual(clean_name("  Sam   Lee "), "Sam Lee")
        self.assertIsNone(clean_name("   "))
        self.assertIsNone(clean_name("x" * 41))

    def test_time(self):
        self.assertTrue(valid_time("09:30"))
        for bad in ["9:30", "09:31", "24:00", "09:60", "ab:cd"]:
            self.assertFalse(valid_time(bad))


class WorkingTogetherTests(unittest.TestCase):
    def test_duplicate_lee_from_milestone_2(self):
        table, line = CustomerTable(), WalkInList()
        add_walkin(table, line, "3135550001", "Sam")
        add_walkin(table, line, "3135550002", "Lee")
        add_walkin(table, line, "3135550003", "Maya")
        self.assertIn("already", add_walkin(table, line, "3135550002", None))
        self.assertEqual(line.size, 3)

    def test_two_different_people_named_lee(self):
        table, line = CustomerTable(), WalkInList()
        add_walkin(table, line, "3135550001", "Lee")
        add_walkin(table, line, "3135550002", "Lee")
        self.assertEqual(line.size, 2)

    def test_next_appointment_message(self):
        table, schedule = CustomerTable(), Schedule()
        table.add(Customer("3135550010", "Alex"))
        schedule.insert("14:00", "3135550010")
        self.assertIn("in 15 min", next_appointment_message(table, schedule, "13:45"))
        self.assertIn("less than", next_appointment_message(table, schedule, "13:45"))
        self.assertNotIn("less than", next_appointment_message(table, schedule, "12:00"))
        self.assertIn("No more", next_appointment_message(table, schedule, "15:00"))


class SaveLoadTests(unittest.TestCase):
    def test_save_then_load(self):
        with tempfile.TemporaryDirectory() as d:
            barbershop.DATA_FILE = os.path.join(d, "data.json")
            table, line, schedule = CustomerTable(), WalkInList(), Schedule()
            add_walkin(table, line, "3135550001", "Sam")
            table.add(Customer("3135550003", "Jo"))
            schedule.insert("09:30", "3135550003")
            barbershop.save(table, line, schedule)
            table2, line2, schedule2 = barbershop.load()
            self.assertEqual(line2.to_list(), ["3135550001"])
            self.assertTrue(table2.get("3135550001").waiting)
            self.assertEqual(schedule2.to_list(), [("09:30", "3135550003")])

    def test_bad_file_is_kept_and_program_starts_empty(self):
        with tempfile.TemporaryDirectory() as d:
            barbershop.DATA_FILE = os.path.join(d, "data.json")
            with open(barbershop.DATA_FILE, "w") as f:
                f.write("not json")
            table, line, schedule = barbershop.load()
            self.assertEqual(table.size, 0)
            self.assertTrue(os.path.exists(barbershop.DATA_FILE + ".bad"))


if __name__ == "__main__":
    unittest.main()

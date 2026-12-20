# timing for the hash table, the tree, and the linked list
import random
import time

from barbershop import Customer, CustomerTable, Schedule, WalkInList


def timer(fn):
    start = time.perf_counter()
    fn()
    return time.perf_counter() - start


random.seed(1)

print("1) finding a customer by phone number (1000 lookups)")
for n in [1000, 10000, 100000]:
    phones = list(dict.fromkeys(str(random.randrange(10**9, 10**10)) for _ in range(n)))
    table = CustomerTable()
    plain_list = []
    for p in phones:
        table.add(Customer(p, "x"))
        plain_list.append(Customer(p, "x"))
    picks = random.sample(phones, 1000)
    t_hash = timer(lambda: [table.get(p) for p in picks])
    # the list search is slow, so time 100 lookups and multiply by 10
    t_list = timer(lambda: [next(c for c in plain_list if c.phone == p) for p in picks[:100]]) * 10
    print(f"  {len(phones):>6} customers: hash table {t_hash*1000:.1f} ms, "
          f"list search {t_list*1000:.0f} ms, longest chain {table.longest_chain()}")

print("\n2) tree height when booking in order vs random order")
for n in [100, 300, 800]:
    times = [f"{i:04d}" for i in range(n)]
    in_order, shuffled = Schedule(), Schedule()
    for t in times:
        in_order.insert(t, "p")
    mixed = times[:]
    random.shuffle(mixed)
    for t in mixed:
        shuffled.insert(t, "p")
    print(f"  {n:>5} appointments: in order height {in_order.height()}, random height {shuffled.height()}")

print("\n3) linked list, 100000 adds then 100000 serves")
line = WalkInList()
t_add = timer(lambda: [line.add(str(i)) for i in range(100000)])
t_serve = timer(lambda: [line.serve_next() for _ in range(100000)])
print(f"  add {t_add*1000:.0f} ms, serve {t_serve*1000:.0f} ms")

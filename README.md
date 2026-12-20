# Barbershop and Salon Appointment Manager (Milestone 3)

Terminal program for a front desk. It uses a linked list (walk-in line),
a binary search tree (appointments), and a hash table (customers by phone number).

## Run it
    python barbershop.py

The data is saved to barbershop_data.json in the same folder.

## Run the tests and the timing script
    python -m unittest
    python benchmark.py

## Run it in Docker
    docker build -t barbershop .
    docker run -it --rm -v barbershop-data:/data barbershop

The -it is needed because the program waits for typing. The -v keeps the saved
data between runs. To run it with no network access, add --network none.

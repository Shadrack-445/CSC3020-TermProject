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

Project Title - Barber Shop & Salon Platform Two customers: the business owner and the person receiving the service. For the business, it's a marketing platform and business management platform, with financial stats and possibly advice. For the consumer, it's an easy way to find barber shops and salons near you; you can leave reviews, possibly earn credits for discounted service. etc. Shadrack Omondi - CSC 3020 A placeholder section for “Setup Instructions” (this will be updated in later milestones). Milestone 2: Added Docker setup. See Confluence for details. My confluence link: https://somondi.atlassian.net/wiki/spaces/~71202087cc7b266b34410d96f5da1195b7d6cc/pages/655363/CSC3020+Term+Project+Milestone+1?atlOrigin=eyJpIjoiOTI2NjM4MjExYTE0NDIwYzlkMDdmMDZmMWJmZmQ5NjMiLCJwIjoiYyJ9 Milestone-3: Explored AI-assisted tools for project documentation and design (see Confluence for details): https://somondi.atlassian.net/wiki/spaces/~71202087cc7b266b34410d96f5da1195b7d6cc/pages/16089090/Milestone+3+AI-Assisted+Tools+and+Ethics

“Final Prototype & Documentation”: https://somondi.atlassian.net/wiki/spaces/~71202087cc7b266b34410d96f5da1195b7d6cc/pages/21659650/CSC3020+Final+Milestone

import asyncio
import random
from typing import List
from backend.models import HotelSearchFilters, HotelOption

class ScraperEngine:
    def __init__(self):
        # In a real scenario, we would initialize Playwright browsers here
        pass
        
    async def search_all(self, filters: HotelSearchFilters) -> List[HotelOption]:
        """
        Orchestrates parallel searches across multiple platforms.
        This mock implementation simulates the delay and returns structured data.
        """
        print(f"Starting rigorous search for: {filters}")
        
        # Simulate network latency and rigorous scraping
        await asyncio.sleep(3.0) 
        
        platforms = ["Booking.com", "MakeMyTrip", "ClearTrip", "Oyo"]
        results = []
        
        # Generate mock results
        hotel_names = [
            "Grand Plaza Hotel", "Ocean View Resort", "City Center Inn",
            "Mountain Retreat", "Sunset Boulevard Hotel", "Budget Stay"
        ]
        
        for platform in platforms:
            for _ in range(random.randint(2, 5)):
                price = round(random.uniform(50.0, 300.0), 2)
                rating = round(random.uniform(3.5, 5.0), 1)
                distance = round(random.uniform(0.5, 15.0), 1)
                
                results.append(HotelOption(
                    name=f"{random.choice(hotel_names)} ({platform})",
                    price=price,
                    currency="USD",
                    rating=rating,
                    reviews_count=random.randint(50, 2000),
                    distance_from_center=f"{distance} km",
                    source=platform,
                    url=f"https://www.{platform.lower().replace('.', '')}.com/search",
                    image_url=f"https://picsum.photos/seed/{random.randint(1,1000)}/400/300"
                ))
                
        return results

    def sort_results(self, results: List[HotelOption], by: str) -> List[HotelOption]:
        if by == "price":
            return sorted(results, key=lambda x: x.price)
        elif by == "rating":
            return sorted(results, key=lambda x: x.rating, reverse=True)
        elif by == "distance":
            return sorted(results, key=lambda x: float(x.distance_from_center.split()[0]))
        return results

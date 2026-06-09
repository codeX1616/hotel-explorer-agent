from pydantic import BaseModel, Field
from typing import Optional, List

class HotelSearchFilters(BaseModel):
    location: Optional[str] = Field(None, description="City or location to search for hotels")
    checkin_date: Optional[str] = Field(None, description="Check-in date in YYYY-MM-DD format")
    checkout_date: Optional[str] = Field(None, description="Check-out date in YYYY-MM-DD format")
    guests: Optional[int] = Field(None, description="Number of guests")
    rooms: Optional[int] = Field(None, description="Number of rooms")
    
    def is_complete(self) -> bool:
        return all([self.location, self.checkin_date, self.checkout_date, self.guests])

class HotelOption(BaseModel):
    name: str
    price: float
    currency: str
    rating: float
    reviews_count: int
    distance_from_center: str
    source: str
    url: str
    image_url: str

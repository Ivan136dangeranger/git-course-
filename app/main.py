from datetime import date
from decimal import Decimal

from fastapi import FastAPI, HTTPException, Query, Path, Body
from pydantic import BaseModel, Field


class PropertyCreate(BaseModel):
    name: str = Field(max_length=50)
    price_per_night: Decimal = Field(gt=0)
    city: str = Field(min_length=2)
    rooms_count: int = Field(gt=0)
    max_guests: int = Field(gt=0)
    comment: str | None = Field(default=None, max_length=200)

class BookingCreate(BaseModel):
    property_id: int = Field(gt=0)
    check_in: date
    check_out: date
    guests_count: int = Field(gt=0)



app = FastAPI()



properties = [
    {"id": 1, "name": "Modern Condo", "city": "Phuket"},
    {"id": 2, "name": "Ocean View Villa", "city": "Da Nang"},
    {"id": 3, "name": "Cozy Studio", "city": "Chiang Mai"},
]

@app.get('/properties/{property_id}')
async def get_property(property_id: int = Path(ge=1)):
    for prop in properties:
        if prop['id'] == property_id:
            return prop

    raise HTTPException(status_code=404, detail="Property not found!")

@app.get('/properties/{property_id}/photos/{photo_id}')
async def get_property_photo(property_id: int = Path(ge=1), photo_id: int = Path(ge=1)):
    for prop in properties:
        if prop['id'] == property_id:
            return {'property_id': property_id, 'photo_id': photo_id}
    raise HTTPException(status_code=404, detail='Property not found')

class PropertyFilter(BaseModel):
    city: str | None = Field(default=None, min_length=2, max_length=50)
    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)



@app.get('/properties/')
async def get_properties(filters: PropertyFilter = Query()):
    if filters.city is None:
        return properties[filters.offset:filters.offset+filters.limit]

    filtered_properties = []

    for prop in properties:
        if filters.city.lower() == prop['city'].lower():
            filtered_properties.append(prop)

    return filtered_properties[filters.offset:filters.offset+filters.limit]

@app.post('/properties/')
async def create_property(property_data: PropertyCreate):
    new_property = property_data.model_dump()
    new_property['id'] = max([prop['id'] for prop in properties]) + 1
    properties.append(new_property)
    return new_property

@app.post('/bookings/')
async def create_booking(booking: BookingCreate, notify: bool = Body(default=True)):
    return {'booking': booking, 'notify': notify}


# Git practice

from typing import Optional
import itertools

# Simulated in-memory "database" table
restaurants_table = [
    {
        "id": 1,
        "name": "Salisbury Arms",
        "distance_from_office_in_minutes": 10,
    }
]
restaurant_id_counter = itertools.count(start=1)  # auto-incrementing ID


class AddRestaurant0Type:
    """
    inv:
        isinstance(self.name, str)
        isinstance(self.distanceFromOfficeInMinutes, int)
        self.distanceFromOfficeInMinutes >= 0
    """
    name: str
    distanceFromOfficeInMinutes: int

    def __init__(self, name: str, distanceFromOfficeInMinutes: int):
        assert isinstance(name, str)
        assert isinstance(distanceFromOfficeInMinutes, int)
        assert distanceFromOfficeInMinutes >= 0
        self.name = name
        self.distanceFromOfficeInMinutes = distanceFromOfficeInMinutes


class AddRestaurantStep1Payload:
    """
    inv:
        isinstance(self.restaurantDetails, AddRestaurant0Type)
    """
    restaurantDetails: AddRestaurant0Type


class InsertRestaurantParams:
    """
    pre:
        isinstance(restaurant_name, str)
        isinstance(distance, int)
        distance >= 0
    inv:
        isinstance(self.restaurant_name, str)
        isinstance(self.distance, int)
        self.distance >= 0
    """

    restaurant_name: str
    distance: int

    def __init__(self, restaurant_name: str, distance: int):
        assert isinstance(restaurant_name, str)
        assert isinstance(distance, int)
        assert distance >= 0
        self.restaurant_name = restaurant_name
        self.distance = distance


class InsertRestaurantResult:
    """
    inv:
        self.id is None or isinstance(self.id, int)
    post[__init__]:
        self.id is None or isinstance(self.id, int)
    """
    id: Optional[int] = None

    def __init__(self, id: Optional[int] = None):
        assert id is None or isinstance(id, int)
        self.id = id


def processing_add(name: str) -> None:
    """
    pre:
        isinstance(name, str)
        len(name) > 0     # Non-empty name required by business logic
    post:
        True  # Function returns None and mutates global table

    The function adds a new restaurant with a default distance of 10.
    """
    assert isinstance(name, str)
    assert len(name) > 0

    restaurant_details = AddRestaurant0Type(
        name=name,
        distanceFromOfficeInMinutes=10
    )
    print(f"{restaurant_details.name} is {restaurant_details.distanceFromOfficeInMinutes}")

    # Business validation
    if not restaurant_details.name:
        raise ValueError("Restaurant name cannot be empty")
    if restaurant_details.distanceFromOfficeInMinutes < 0:
        raise ValueError("Distance from office must be a non-negative integer")

    insert_params = InsertRestaurantParams(
        restaurant_name=restaurant_details.name,
        distance=restaurant_details.distanceFromOfficeInMinutes,
    )

    # Simulated SQL insert
    new_id = next(restaurant_id_counter)

    # BUG: restaurant_id_counter starts at 1, but table already contains id=1.
    # Duplicate primary keys possible. Contractable, but left visible.

    new_restaurant = {
        "id": new_id,
        "name": insert_params.restaurant_name,
        "distance_from_office_in_minutes": insert_params.distance,
    }

    # Pre-append assertion: new id should not already exist
    assert all(r["id"] != new_id for r in restaurants_table)

    restaurants_table.append(new_restaurant)
    print(restaurants_table)

    result = InsertRestaurantResult(id=new_id)

    # Suspicious invariant from original code:
    # `assert restaurants_table[0]["name"] != restaurants_table[1]["name"]`
    # This assertion fails if adding a restaurant with the same name as the first.
    # It enforces a uniqueness constraint that was not documented elsewhere.

    assert restaurants_table[0]["name"] != restaurants_table[1]["name"]

    if result.id is None:
        raise RuntimeError("Failed to insert new restaurant")

    # Function returns nothing

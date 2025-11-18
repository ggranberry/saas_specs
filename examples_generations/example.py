from typing import Optional
import itertools


def foo(x: int) -> int:
    """
    post: __return__ == 0
    """
    y = x + 1
    return y


# Simulated in-memory "database" table
restaurants_table = [
    {
        "id": 1,
        "name": "Salisbury Arms",
        "distance_from_office_in_minutes": 10,
    }
]
restaurant_id_counter = itertools.count(start=1)  # auto-incrementing ID


# Model from previous step (imported in real code)
class AddRestaurant0Type:
    name: str
    distanceFromOfficeInMinutes: int

    def __init__(self, name: str, distanceFromOfficeInMinutes: int):
        self.name = name
        self.distanceFromOfficeInMinutes = distanceFromOfficeInMinutes


class AddRestaurantStep1Payload:
    restaurantDetails: AddRestaurant0Type


class InsertRestaurantParams:
    restaurant_name: str
    distance: int

    def __init__(self, restaurant_name: str, distance: int):
        self.restaurant_name = restaurant_name
        self.distance = distance


class InsertRestaurantResult:
    id: Optional[int] = None

    def __init__(self, id: Optional[int] = None):
        self.id = id


def processing_add(name: str) -> None:
    """
    pre: name != ""
    pre: len(restaurants_table) == 1
    post: len(restaurants_table) == 2
    post: restaurants_table[0]["id"] != restaurants_table[1]["id"]
    """

    restaurant_details = AddRestaurant0Type(name=name, distanceFromOfficeInMinutes=10)

    print(
        f"{restaurant_details.name} is {restaurant_details.distanceFromOfficeInMinutes}"
    )

    # Validate input data
    if not restaurant_details.name:
        raise ValueError("Restaurant name cannot be empty")
    if restaurant_details.distanceFromOfficeInMinutes < 0:
        raise ValueError("Distance from office must be a non-negative integer")

    # Prepare "insert parameters"
    insert_params = InsertRestaurantParams(
        restaurant_name=restaurant_details.name,
        distance=restaurant_details.distanceFromOfficeInMinutes,
    )

    # --- Simulated SQL ---
    # INSERT INTO restaurants (name, distance_from_office_in_minutes)
    # VALUES (:restaurant_name, :distance)
    # RETURNING id

    new_id = next(restaurant_id_counter)
    new_restaurant = {
        "id": new_id,
        "name": insert_params.restaurant_name,
        "distance_from_office_in_minutes": insert_params.distance,
    }
    restaurants_table.append(new_restaurant)

    print(restaurants_table)

    # Simulated result object like you'd get from `RETURNING id`
    result = InsertRestaurantResult(id=new_id)

    assert restaurants_table[0]["name"] != restaurants_table[1]["name"]

    if result.id is None:
        raise RuntimeError("Failed to insert new restaurant")

    # Function returns nothing

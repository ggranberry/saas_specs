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


# Model from previous step (imported in real code)
class AddRestaurant0Type:
    name: str
    distanceFromOfficeInMinutes: int

    def __init__(self, name: str, distanceFromOfficeInMinutes: int):
        self.name = name
        self.distanceFromOfficeInMinutes = distanceFromOfficeInMinutes


class AddRestaurantStep1Payload:
    restaurantDetails: AddRestaurant0Type


# class InsertRestaurantParams:
#     restaurant_name: str
#     distance: int
#
#     def __init__(self, restaurant_name: str, distance: int):
#         self.restaurant_name = restaurant_name
#         self.distance = distance
#
#
# class InsertRestaurantResult:
#     id: Optional[int] = None
#
#     def __init__(self, id: Optional[int] = None):
#         self.id = id
#

def processing_add(name: str) -> None:
    """
    pre: len(name) > 0  # Restaurant name cannot be empty
    pre: all(restaurant["name"] != name for restaurant in restaurants_table)  # No duplicate names
    post: len(restaurants_table) == __old__.len(restaurants_table) + 1  # Table grows by 1
    post: restaurants_table[-1]["name"] == name  # Last entry has the provided name
    post: restaurants_table[-1]["distance_from_office_in_minutes"] == 10  # Distance is fixed at 10
    post: all(restaurant["id"] is not None for restaurant in restaurants_table)  # All entries have IDs
    post: len(set(restaurant["id"] for restaurant in restaurants_table)) == len(restaurants_table)  # IDs are unique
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


# Contracts for class constructors
class AddRestaurant0Type:
    def __init__(self, name: str, distanceFromOfficeInMinutes: int):
        """
        pre: len(name) > 0  # Name cannot be empty
        pre: distanceFromOfficeInMinutes >= 0  # Distance must be non-negative
        post: self.name == name
        post: self.distanceFromOfficeInMinutes == distanceFromOfficeInMinutes
        """
        self.name = name
        self.distanceFromOfficeInMinutes = distanceFromOfficeInMinutes


class InsertRestaurantParams:
    def __init__(self, restaurant_name: str, distance: int):
        """
        pre: len(restaurant_name) > 0  # Restaurant name cannot be empty
        pre: distance >= 0  # Distance must be non-negative
        post: self.restaurant_name == restaurant_name
        post: self.distance == distance
        """
        self.restaurant_name = restaurant_name
        self.distance = distance


class InsertRestaurantResult:
    def __init__(self, id: Optional[int] = None):
        """
        pre: id is None or id > 0  # ID should be positive if provided
        post: self.id == id
        """
        self.id = id


# Stateful invariant for the global restaurants table
class RestaurantTableInvariant:
    """
    inv: 
        len(restaurants_table) >= 1  # Table always has at least the initial entry
        all(isinstance(restaurant["id"], int) for restaurant in restaurants_table)  # IDs are integers
        all(restaurant["id"] > 0 for restaurant in restaurants_table)  # IDs are positive
        all(len(restaurant["name"]) > 0 for restaurant in restaurants_table)  # No empty names
        all(restaurant["distance_from_office_in_minutes"] >= 0 for restaurant in restaurants_table)  # Non-negative distances
        len(set(restaurant["id"] for restaurant in restaurants_table)) == len(restaurants_table)  # Unique IDs
    """
    pass

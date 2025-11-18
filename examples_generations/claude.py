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
    """
    inv:
        len(self.name) > 0
        # Restaurant name must not be empty
        self.distanceFromOfficeInMinutes >= 0
        # Distance must be non-negative
    """
    name: str
    distanceFromOfficeInMinutes: int
    
    def __init__(self, name: str, distanceFromOfficeInMinutes: int):
        """
        pre:
            len(name) > 0
            # Name must be non-empty string
            distanceFromOfficeInMinutes >= 0
            # Distance must be non-negative
        post:
            self.name == name
            self.distanceFromOfficeInMinutes == distanceFromOfficeInMinutes
        """
        assert len(name) > 0, "Name cannot be empty"
        assert distanceFromOfficeInMinutes >= 0, "Distance must be non-negative"
        self.name = name
        self.distanceFromOfficeInMinutes = distanceFromOfficeInMinutes


class AddRestaurantStep1Payload:
    """
    inv:
        hasattr(self, 'restaurantDetails')
        isinstance(self.restaurantDetails, AddRestaurant0Type)
    """
    restaurantDetails: AddRestaurant0Type


class InsertRestaurantParams:
    """
    inv:
        len(self.restaurant_name) > 0
        # Restaurant name must not be empty
        self.distance >= 0
        # Distance must be non-negative
    """
    restaurant_name: str
    distance: int
    
    def __init__(self, restaurant_name: str, distance: int):
        """
        pre:
            len(restaurant_name) > 0
            distance >= 0
        post:
            self.restaurant_name == restaurant_name
            self.distance == distance
        """
        assert len(restaurant_name) > 0, "Restaurant name cannot be empty"
        assert distance >= 0, "Distance must be non-negative"
        self.restaurant_name = restaurant_name
        self.distance = distance


class InsertRestaurantResult:
    """
    inv:
        self.id is None or self.id > 0
        # ID must be None or a positive integer
    """
    id: Optional[int] = None
    
    def __init__(self, id: Optional[int] = None):
        """
        pre:
            id is None or id > 0
            # ID must be None or positive
        post:
            self.id == id
        """
        assert id is None or id > 0, "ID must be None or positive"
        self.id = id


def processing_add(name: str) -> None:
    """
    pre:
        isinstance(name, str)
        len(name) > 0
        # Name must be a non-empty string
        len(restaurants_table) >= 1
        # Table must have at least the initial restaurant
    post:
        len(restaurants_table) == len(__old__.restaurants_table) + 1
        # Exactly one restaurant added
        restaurants_table[-1]["name"] == name
        # The new restaurant has the correct name
        restaurants_table[-1]["distance_from_office_in_minutes"] == 10
        # Distance is set to 10 as hardcoded
        restaurants_table[-1]["id"] > 0
        # New restaurant has valid positive ID
        all(restaurants_table[i]["id"] != restaurants_table[j]["id"] for i in range(len(restaurants_table)) for j in range(i+1, len(restaurants_table)))
        # All restaurant IDs must be unique
    """
    assert isinstance(name, str), "Name must be a string"
    assert len(name) > 0, "Name cannot be empty"
    
    initial_table_length = len(restaurants_table)
    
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
    new_id = next(restaurant_id_counter)
    assert new_id > 0, "Generated ID must be positive"
    
    # Check for duplicate IDs before insertion
    assert all(r["id"] != new_id for r in restaurants_table), "Duplicate ID detected"
    
    new_restaurant = {
        "id": new_id,
        "name": insert_params.restaurant_name,
        "distance_from_office_in_minutes": insert_params.distance,
    }
    
    restaurants_table.append(new_restaurant)
    
    # Verify insertion succeeded
    assert len(restaurants_table) == initial_table_length + 1, "Restaurant not added"
    assert restaurants_table[-1]["id"] == new_id, "ID mismatch after insertion"
    
    print(restaurants_table)
    
    # Simulated result object like you'd get from `RETURNING id`
    result = InsertRestaurantResult(id=new_id)
    
    # BUG FOUND: This assertion will fail when there's only 1 restaurant in table
    # It assumes index [1] exists, but initially only index [0] exists
    assert len(restaurants_table) > 1, "Need at least 2 restaurants for comparison"
    assert restaurants_table[0]["name"] != restaurants_table[1]["name"]
    
    if result.id is None:
        raise RuntimeError("Failed to insert new restaurant")
    
    # Function returns nothing

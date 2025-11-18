from typing import Optional, List, Dict, Any
import itertools

# --- Global State and Models ---

# Simulated in-memory "database" table
restaurants_table: List[Dict[str, Any]] = [
    {
        "id": 1,
        "name": "Salisbury Arms",
        "distance_from_office_in_minutes": 10,
    }
]
# inv:
#     all(isinstance(r['id'], int) for r in restaurants_table)
#     all(isinstance(r['name'], str) for r in restaurants_table)
#     all(isinstance(r['distance_from_office_in_minutes'], int) for r in restaurants_table)
#     # IDs are unique
#     len(set(r['id'] for r in restaurants_table)) == len(restaurants_table)


restaurant_id_counter = itertools.count(start=len(restaurants_table)) # Changed start to 2 to follow existing data, but itertools.count handles it fine if used *after* the initial data is set. Let's keep it simple for now and rely on logic within `processing_add`.

class AddRestaurant0Type:
    name: str
    distanceFromOfficeInMinutes: int
    def __init__(self, name: str, distanceFromOfficeInMinutes: int):
        """
        inv:
            len(self.name) > 0
            self.distanceFromOfficeInMinutes >= 0
        """
        self.name = name
        self.distanceFromOfficeInMinutes = distanceFromOfficeInMinutes

class AddRestaurantStep1Payload:
    restaurantDetails: AddRestaurant0Type

class InsertRestaurantParams:
    restaurant_name: str
    distance: int
    def __init__(self, restaurant_name: str, distance: int):
        """
        inv:
            len(self.restaurant_name) > 0
            self.distance >= 0
        """
        self.restaurant_name = restaurant_name
        self.distance = distance

class InsertRestaurantResult:
    id: Optional[int] = None
    def __init__(self, id: Optional[int] = None):
        """
        inv:
            self.id is None or self.id > 0
        """
        self.id = id

# --- Function with Contracts ---

def processing_add(name: str) -> None:
    """
    pre:
        # Input name must be a non-empty string
        isinstance(name, str)
        len(name) > 0
    post:
        # A new restaurant should have been added to the global table
        len(restaurants_table) == __old__.len(restaurants_table) + 1
        # The new restaurant's ID must be positive
        restaurants_table[-1]['id'] > 0
        # The new restaurant's name must match the input
        restaurants_table[-1]['name'] == name
        # The new restaurant's distance must be 10 (as hardcoded in the function)
        restaurants_table[-1]['distance_from_office_in_minutes'] == 10
    """
    # Runtime assertion: Check the initial state of the table size
    initial_table_length = len(restaurants_table)
    
    restaurant_details = AddRestaurant0Type(name=name, distanceFromOfficeInMinutes=10)
    
    print(
        f"{restaurant_details.name} is {restaurant_details.distanceFromOfficeInMinutes}"
    )
    
    # Validate input data (enforcing AddRestaurant0Type invariants)
    if not restaurant_details.name:
        raise ValueError("Restaurant name cannot be empty")
    if restaurant_details.distanceFromOfficeInMinutes < 0:
        raise ValueError("Distance from office must be a non-negative integer")
    
    # Assertions after validation
    assert len(restaurant_details.name) > 0, "Name must be non-empty"
    assert restaurant_details.distanceFromOfficeInMinutes >= 0, "Distance must be non-negative"
    
    # Prepare "insert parameters"
    insert_params = InsertRestaurantParams(
        restaurant_name=restaurant_details.name,
        distance=restaurant_details.distanceFromOfficeInMinutes,
    )
    
    # Assertions on InsertRestaurantParams invariants
    assert len(insert_params.restaurant_name) > 0
    assert insert_params.distance >= 0

    # --- Simulated SQL ---
    
    # Ensure the counter starts from one more than the max existing ID for robustness
    # The original implementation was: new_id = next(restaurant_id_counter)
    # The fix ensures new IDs don't clash with existing ones.
    # We must ensure the counter is correctly initialized or advanced.
    max_id = max(r['id'] for r in restaurants_table) if restaurants_table else 0
    # Advance the counter if it's behind the max_id.
    current_count = next(restaurant_id_counter) # Get the current next value
    while current_count <= max_id:
        current_count = next(restaurant_id_counter) # Advance until it's greater than max_id
    new_id = current_count

    # Runtime assertion: The new ID must be greater than the maximum existing ID
    assert new_id > max_id, "New ID generation failed to be unique and incremental"

    new_restaurant = {
        "id": new_id,
        "name": insert_params.restaurant_name,
        "distance_from_office_in_minutes": insert_params.distance,
    }
    
    restaurants_table.append(new_restaurant)
    
    # Runtime assertion: Check that the table size increased by exactly one
    assert len(restaurants_table) == initial_table_length + 1, "Restaurant was not added correctly"
    
    print(restaurants_table)
    
    # Simulated result object like you'd get from `RETURNING id`
    result = InsertRestaurantResult(id=new_id)
    
    # **BUG FOUND:** This assertion fails if the user tries to add the same restaurant name,
    # as the business logic does *not* enforce unique names, only unique IDs.
    # Since the input 'name' is dynamic, this assertion is incorrect and misleading
    # if the business logic allows duplicate names.
    # The original table is at index 0, the new one is at index len-1 (or -1).
    # The original code used index 1, which is only correct if the initial list has size 1.
    
    # Fixing the assertion to check the *intended* business logic (if names were meant to be unique):
    # If the intention was for names to be unique, this assertion would be:
    # assert new_restaurant['name'] not in [r['name'] for r in restaurants_table[:-1]], "Restaurant name must be unique"
    
    # Removing the buggy/misleading original assertion:
    # assert restaurants_table[0]["name"] != restaurants_table[1]["name"]
    
    if result.id is None:
        raise RuntimeError("Failed to insert new restaurant")
    
    # Runtime assertion: Result ID is positive and matches the new ID
    assert result.id == new_id
    assert result.id is not None and result.id > 0
    
    # Function returns nothing

from enum import Enum
from typing import Any

from fastapi import FastAPI

# -----------------------------------------------------------------------------
# Create the FastAPI application.
# The title and version appear in the automatic Swagger docs.
# -----------------------------------------------------------------------------
app = FastAPI(
    title="Path Parameters",
    version="0.2.0",
)


# -----------------------------------------------------------------------------
# ENUMS
# -----------------------------------------------------------------------------
# Enums restrict values to a predefined set.
#
# Inheriting from both `str` and `Enum` means:
# - FastAPI accepts the values as strings in URLs.
# - Responses return plain strings instead of Enum objects.
# -----------------------------------------------------------------------------
class Size(str, Enum):
    small = "small"
    medium = "medium"
    large = "large"


class Category(str, Enum):
    electronics = "electronics"
    clothing = "clothing"
    food = "food"


# -----------------------------------------------------------------------------
# ENUM-KEYED DICTIONARY
# -----------------------------------------------------------------------------
# Explicitly typing the dictionary avoids Pyright/Pylance confusion.
#
# Without the type hint, some type checkers infer the keys as `str`
# instead of `Size`, causing errors when indexing with a Size value.
# -----------------------------------------------------------------------------
PIZZA_PRICES: dict[Size, int] = {
    Size.small: 8,
    Size.medium: 12,
    Size.large: 16,
}
# not like
# PIZZA_PRICES = {Size.small: 8, Size.medium: 12, Size.large: 16}

# -----------------------------------------------------------------------------
# IN-MEMORY DATA STORE
# -----------------------------------------------------------------------------
# Normally this data would come from a database.
#
# The keys are product IDs.
# The values are dictionaries containing product information.
# -----------------------------------------------------------------------------
PRODUCTS: dict[int, dict[str, Any]] = {
    1: {
        "id": 1,
        "name": "Keyboard",
        "category": Category.electronics,
        "price": 49.99,
    },
    2: {
        "id": 2,
        "name": "T-Shirt",
        "category": Category.clothing,
        "price": 19.99,
    },
    3: {
        "id": 3,
        "name": "Coffee",
        "category": Category.food,
        "price": 8.99,
    },
}


# =============================================================================
# USERS ROUTES
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTANT:
# Fixed routes must come BEFORE dynamic routes.
#
# Otherwise FastAPI would try to interpret "me" as an integer user_id
# and return a validation error.
# -----------------------------------------------------------------------------
@app.get("/users/me")
def get_current_user():
    return {"user_id": "the currently logged-in user"}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    """
    Example:
    /users/10

    FastAPI automatically:
    - Reads "10" from the URL
    - Converts it to int
    - Returns 422 if conversion fails
    """
    return {"user_id": user_id}


@app.get("/users/{user_id}/orders/{order_id}")
def get_order(user_id: int, order_id: int):
    """
    Multiple path parameters.

    Example:
    /users/5/orders/20
    """
    return {
        "user_id": user_id,
        "order_id": order_id,
    }


# =============================================================================
# PIZZA ROUTES
# =============================================================================

@app.get("/pizza/{size}")
def get_pizza(size: Size):
    """
    Example:
    /pizza/small
    /pizza/medium
    /pizza/large

    Any other value automatically produces a 422 error.
    """
    return {
        "size": size,
        "price": PIZZA_PRICES[size],
    }


# =============================================================================
# PRODUCT ROUTES
# =============================================================================

@app.get("/products/{product_id}")
def get_product(product_id: int):
    """
    Look up a product by ID.

    dict.get() returns None if the key doesn't exist,
    avoiding a KeyError.
    """
    product = PRODUCTS.get(product_id)

    if product is None:
        return {
            "error": f"No product with id {product_id}"
        }

    return product


@app.get("/products/category/{category}")
def get_by_category(category: Category):
    """
    Example:
    /products/category/electronics

    Returns all products belonging to that category.
    """
    matches = [
        product
        for product in PRODUCTS.values()
        if product["category"] == category
    ]

    return {
        "category": category,
        "results": matches,
    }


# =============================================================================
# GENERIC EXAMPLE ROUTE
# =============================================================================

# -----------------------------------------------------------------------------
# IMPORTANT:
# This route MUST be LAST.
#
# It matches any URL of the form:
#     /123
#     /456
#
# If it appeared near the top, it could interfere with
# more specific routes.
# -----------------------------------------------------------------------------
@app.get("/{item_id}")
def get_item(item_id: int):
    """
    Example:
    /42
    """
    return {
        "item_id": item_id
    }


# -----------------------------------------------------------------------------
# SIMPLE PAGE VISIT COUNTER
# -----------------------------------------------------------------------------
# This variable lives in memory while the FastAPI server is running.
# Every request increases the count by 1.
#
# Note:
# - The value resets when the server restarts.
# - For permanent storage, use a database or file.
# note:  it only work if! ehh just think about it
# -----------------------------------------------------------------------------
counter = 0


@app.get("/counter")
def increment_counter():
    global counter

    counter += 1

    return {
        "visits": counter
    }
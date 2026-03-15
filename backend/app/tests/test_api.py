import os

# Ensure the app can mount the static directory while tests run from the workspace root.
os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from fastapi.testclient import TestClient
import pytest

from app.main import app
from app.database import Base, engine, Session
from app.models.category import Category
from app.models.product import Product


@pytest.fixture(scope="module", autouse=True)
def setup_database():
    """Ensure the test database is initialized and seeded for endpoint tests."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with Session() as db:
        electronics = Category(name="Electronics", slug="electronics")
        clothing = Category(name="Clothing", slug="clothing")
        db.add_all([electronics, clothing])
        db.commit()
        db.refresh(electronics)
        db.refresh(clothing)

        laptop = Product(
            product_name="Laptop",
            description="A powerful laptop",
            price=1500.00,
            category_id=electronics.id_category,
            image_url="https://example.com/laptop.png",
        )
        tshirt = Product(
            product_name="T-Shirt",
            description="Comfortable cotton t-shirt",
            price=25.0,
            category_id=clothing.id_category,
            image_url="https://example.com/tshirt.png",
        )
        db.add_all([laptop, tshirt])
        db.commit()

    yield

    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as client:
        yield client


def test_get_categories(client: TestClient):
    response = client.get("/api/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert any(c["slug"] == "electronics" for c in data)
    assert any(c["slug"] == "clothing" for c in data)


def test_get_category_by_id(client: TestClient):
    response = client.get("/api/categories/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["slug"] == "electronics"


def test_get_category_not_found(client: TestClient):
    response = client.get("/api/categories/9999")
    assert response.status_code == 404


def test_get_products(client: TestClient):
    response = client.get("/api/products")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert any(p["name"] == "Laptop" for p in data["products"])


def test_get_product_by_id(client: TestClient):
    response = client.get("/api/products/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id_product"] == 1
    assert data["category"]["slug"] == "electronics"


def test_get_product_by_id_not_found(client: TestClient):
    response = client.get("/api/products/9999")
    assert response.status_code == 404


def test_get_products_by_category(client: TestClient):
    response = client.get("/api/products/category/1")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert all(p["category"]["id"] == 1 for p in data["products"])


def test_get_products_by_category_not_found(client: TestClient):
    response = client.get("/api/products/category/9999")
    assert response.status_code == 404


def test_cart_endpoints_workflow(client: TestClient):
    cart = {}

    response = client.post("/api/cart/add", json={"cart": cart, "product_id": 1, "quantity": 2})
    assert response.status_code == 200
    cart = response.json()["cart"]
    assert cart == {"1": 2}

    response = client.put("/api/cart/update", json={"cart": cart, "product_id": 1, "quantity": 3})
    assert response.status_code == 200
    cart = response.json()["cart"]
    assert cart == {"1": 3}

    response = client.post("/api/cart/details", json=cart)
    assert response.status_code == 200
    details = response.json()
    assert details["items_count"] == 3
    assert details["total"] == pytest.approx(1500.0 * 3)

    response = client.post("/api/cart/remove/1", json={"cart": cart})
    assert response.status_code == 200
    assert response.json()["cart"] == {}


def test_cart_add_invalid_quantity(client: TestClient):
    response = client.post("/api/cart/add", json={"cart": {}, "product_id": 1, "quantity": 0})
    assert response.status_code == 400

from fastapi import APIRouter, Depends, status, HTTPException # type: ignore
from sqlalchemy.orm import Session # type: ignore
from typing import Dict
from ..database import get_db
from ..services.cart_service import CartService
from ..schemas.cart import CartItemCreate, CartItemUpdate, CartResponse
from pydantic import BaseModel # type: ignore

router = APIRouter(
    prefix="/api/cart",
    tags=["cart"]
)

# Выносим создание сервиса в зависимость
def get_cart_service(db: Session = Depends(get_db)):
    return CartService(db)

class CartStateRequest(BaseModel):
    cart: Dict[int, int] = {}

class AddToCartRequest(CartStateRequest):
    product_id: int
    quantity: int

class UpdateCartRequest(CartStateRequest):
    product_id: int
    quantity: int

# Используем POST для удаления, так как передаем тело (состояние корзины)
class RemoveFromCartRequest(CartStateRequest):
    pass

@router.post("/details", response_model=CartResponse, status_code=status.HTTP_200_OK)
def get_cart_details(
    cart_data: Dict[int, int], 
    service: CartService = Depends(get_cart_service)
):
    return service.get_cart_details(cart_data)

@router.post("/add", status_code=status.HTTP_200_OK)
def add_to_cart(
    request: AddToCartRequest,
    service: CartService = Depends(get_cart_service)
):
    # Валидация: количество не может быть отрицательным
    if request.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")
        
    item = CartItemCreate(product_id=request.product_id, quantity=request.quantity)
    updated_cart = service.add_to_cart(request.cart, item)
    return {"cart": updated_cart}

@router.put("/update", status_code=status.HTTP_200_OK)
def update_cart_item(
    request: UpdateCartRequest, 
    service: CartService = Depends(get_cart_service)
):
    item = CartItemUpdate(product_id=request.product_id, quantity=request.quantity)
    updated_cart = service.update_cart_item(request.cart, item)
    return {"cart": updated_cart}

@router.post("/remove/{product_id}", status_code=status.HTTP_200_OK)
def remove_from_cart(
    product_id: int, 
    request: RemoveFromCartRequest, 
    service: CartService = Depends(get_cart_service)
):
    # Изменили на POST, так как DELETE с телом — плохая практика
    updated_cart = service.remove_from_cart(request.cart, product_id)
    return {"cart": updated_cart}
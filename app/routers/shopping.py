from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models import User, ShoppingItem
from jinja2 import Environment, FileSystemLoader
from pathlib import Path

router = APIRouter(prefix="/shopping", tags=["shopping"])

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))

@router.get("/", response_class=HTMLResponse)
async def list_shopping(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List shopping items."""
    items = db.query(ShoppingItem).order_by(
        ShoppingItem.is_purchased.asc(),
        ShoppingItem.category,
        ShoppingItem.item
    ).all()

    template = env.get_template("shopping/list.html")
    return template.render(current_user=current_user, items=items)

@router.post("/")
async def add_shopping_item(
    item: str,
    quantity: str = None,
    category: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a shopping item."""
    shopping_item = ShoppingItem(
        item=item,
        quantity=quantity,
        category=category,
        added_by=current_user.id
    )
    db.add(shopping_item)
    db.commit()
    db.refresh(shopping_item)
    return {"id": shopping_item.id, "message": "Item added"}

@router.patch("/{item_id}")
async def update_shopping_item(
    item_id: int,
    is_purchased: bool = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark shopping item purchased/unpurchased."""
    shopping_item = db.query(ShoppingItem).filter(ShoppingItem.id == item_id).first()
    if not shopping_item:
        raise HTTPException(status_code=404, detail="Item not found")

    if is_purchased is not None:
        shopping_item.is_purchased = is_purchased
        if is_purchased:
            shopping_item.purchased_by = current_user.id

    db.commit()
    return {"message": "Item updated"}

@router.delete("/{item_id}")
async def delete_shopping_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a shopping item."""
    shopping_item = db.query(ShoppingItem).filter(ShoppingItem.id == item_id).first()
    if not shopping_item:
        raise HTTPException(status_code=404, detail="Item not found")

    db.delete(shopping_item)
    db.commit()
    return {"message": "Item deleted"}

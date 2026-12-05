"""Learn HTTP requests first, then repeat them with a dummy SQLite database."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from db.tutorial_database import TutorialItem, get_tutorial_db

router = APIRouter(prefix="/tutorial", tags=["tutorial"])


class ItemInput(BaseModel):
    """A complete item for POST and PUT; both fields are required."""

    name: str = Field(min_length=1, max_length=100, examples=["Notebook"])
    price: float = Field(ge=0, examples=[3.5])


class SavedItem(ItemInput):
    """A database item also has an automatically generated ID."""

    model_config = ConfigDict(from_attributes=True)
    id: int


# Lesson 1: receive and return data without saving anything.

@router.get("")
def say_hello(name: str = "student"):
    """GET: try /tutorial?name=Anna to send a query parameter."""
    return {"message": f"Hello, {name}!"}


@router.get("/items/{item_id}")
def example_item(item_id: int):
    """GET: use a path parameter in a fixed example; no stored item is read."""
    return {"id": item_id, "name": "Example item", "price": 10.0}


@router.post("/items")
def example_post(item: ItemInput):
    """POST: receive a JSON body and echo it without saving it."""
    return {"method": "POST", "item": item.model_dump()}


@router.put("/items/{item_id}")
def example_put(item_id: int, item: ItemInput):
    """PUT: send every field for a replacement; this example only echoes it."""
    return {"method": "PUT", "id": item_id, "item": item.model_dump()}


# Lesson 2: save real rows in the separate tutorial.db practice database.

@router.get("/db/items", response_model=list[SavedItem])
def list_items(db: Session = Depends(get_tutorial_db)):
    """Read all dummy items, ordered by ID. A new database returns []."""
    return db.query(TutorialItem).order_by(TutorialItem.id).all()


@router.get("/db/items/{item_id}", response_model=SavedItem)
def read_item(item_id: int, db: Session = Depends(get_tutorial_db)):
    """Read one saved item, or return 404 when it does not exist."""
    item = db.get(TutorialItem, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Tutorial item not found")
    return item


@router.post("/db/items", response_model=SavedItem, status_code=201)
def create_item(item: ItemInput, db: Session = Depends(get_tutorial_db)):
    """INSERT a dummy item, commit it, then return its generated ID."""
    saved = TutorialItem(**item.model_dump())
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


@router.put("/db/items/{item_id}", response_model=SavedItem)
def replace_item(item_id: int, item: ItemInput, db: Session = Depends(get_tutorial_db)):
    """UPDATE an existing row by replacing both name and price."""
    saved = db.get(TutorialItem, item_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="Tutorial item not found")
    saved.name = item.name
    saved.price = item.price
    db.commit()
    db.refresh(saved)
    return saved


@router.delete("/db/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_tutorial_db)):
    """DELETE one dummy row; missing IDs return 404."""
    saved = db.get(TutorialItem, item_id)
    if saved is None:
        raise HTTPException(status_code=404, detail="Tutorial item not found")
    db.delete(saved)
    db.commit()
    return {"message": "Tutorial item deleted", "id": item_id}

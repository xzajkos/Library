from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Book:
    id: Optional[int]
    isbn: str
    title: str
    author: str
    genre: str
    year: int
    copies_total: int
    copies_available: int
    created_at: str


@dataclass
class Member:
    id: Optional[int]
    name: str
    email: str
    phone: str
    address: str
    membership_date: str
    active: bool


@dataclass
class Transaction:
    id: Optional[int]
    book_id: int
    member_id: int
    transaction_type: str
    transaction_date: str
    due_date: Optional[str]
    return_date: Optional[str]
    status: str


import sqlite3
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from database import Database
from models import Book, Member, Transaction


class LibraryManager:
    
    def __init__(self, db: Database):
        self.db = db
        self.borrow_days = 14
    
    def _row_to_book(self, row) -> Book:
        return Book(
            id=row['id'],
            isbn=row['isbn'],
            title=row['title'],
            author=row['author'],
            genre=row['genre'],
            year=row['year'],
            copies_total=row['copies_total'],
            copies_available=row['copies_available'],
            created_at=row['created_at']
        )
    
    def _row_to_member(self, row) -> Member:
        return Member(
            id=row['id'],
            name=row['name'],
            email=row['email'],
            phone=row['phone'],
            address=row['address'],
            membership_date=row['membership_date'],
            active=bool(row['active'])
        )
    
    def _row_to_transaction(self, row) -> Transaction:
        return Transaction(
            id=row['id'],
            book_id=row['book_id'],
            member_id=row['member_id'],
            transaction_type=row['transaction_type'],
            transaction_date=row['transaction_date'],
            due_date=row['due_date'],
            return_date=row['return_date'],
            status=row['status']
        )
    
    def add_book(self, isbn: str, title: str, author: str, genre: str, 
                 year: int, copies: int = 1) -> Book:
        if not title.strip() or not author.strip():
            raise ValueError("Title and author cannot be empty")
        
        if year < 0 or year > datetime.now().year + 1:
            raise ValueError("Invalid year")
        
        if copies < 1:
            raise ValueError("Must have at least 1 copy")
        
        cursor = self.db.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO books (isbn, title, author, genre, year, 
                                 copies_total, copies_available, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (isbn, title, author, genre, year, copies, copies, 
                  datetime.now().isoformat()))
            self.db.conn.commit()
            
            book_id = cursor.lastrowid
            return self.get_book(book_id)
        except sqlite3.IntegrityError:
            raise ValueError("Book with this ISBN already exists")
    
    def get_book(self, book_id: int) -> Optional[Book]:
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_book(row)
        return None
    
    def get_book_by_isbn(self, isbn: str) -> Optional[Book]:
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM books WHERE isbn = ?", (isbn,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_book(row)
        return None
    
    def search_books(self, title: Optional[str] = None, 
                    author: Optional[str] = None,
                    genre: Optional[str] = None,
                    available_only: bool = False) -> List[Book]:
        cursor = self.db.conn.cursor()
        query = "SELECT * FROM books WHERE 1=1"
        params = []
        
        if title:
            query += " AND title LIKE ?"
            params.append(f"%{title}%")
        
        if author:
            query += " AND author LIKE ?"
            params.append(f"%{author}%")
        
        if genre:
            query += " AND genre = ?"
            params.append(genre)
        
        if available_only:
            query += " AND copies_available > 0"
        
        query += " ORDER BY title"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        return [self._row_to_book(row) for row in rows]
    
    def register_member(self, name: str, email: str, phone: str, 
                       address: str) -> Member:
        if not name.strip() or not email.strip():
            raise ValueError("Name and email cannot be empty")
        
        cursor = self.db.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO members (name, email, phone, address, 
                                   membership_date, active)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (name, email, phone, address, 
                  datetime.now().isoformat(), 1))
            self.db.conn.commit()
            
            member_id = cursor.lastrowid
            return self.get_member(member_id)
        except sqlite3.IntegrityError:
            raise ValueError("Member with this email already exists")
    
    def get_member(self, member_id: int) -> Optional[Member]:
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM members WHERE id = ?", (member_id,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_member(row)
        return None
    
    def get_member_by_email(self, email: str) -> Optional[Member]:
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM members WHERE email = ?", (email,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_member(row)
        return None
    
    def get_all_members(self, active_only: bool = False) -> List[Member]:
        cursor = self.db.conn.cursor()
        query = "SELECT * FROM members"
        
        if active_only:
            query += " WHERE active = 1"
        
        query += " ORDER BY name"
        cursor.execute(query)
        rows = cursor.fetchall()
        
        return [self._row_to_member(row) for row in rows]
    
    def borrow_book(self, book_id: int, member_id: int) -> Transaction:
        book = self.get_book(book_id)
        if not book:
            raise ValueError("Book not found")
        
        if book.copies_available < 1:
            raise ValueError("No copies available")
        
        member = self.get_member(member_id)
        if not member:
            raise ValueError("Member not found")
        
        if not member.active:
            raise ValueError("Member account is not active")
        
        active_borrows = self.get_active_borrows(member_id)
        if len(active_borrows) >= 5:
            raise ValueError("Member has reached maximum borrow limit")
        
        due_date = (datetime.now() + timedelta(days=self.borrow_days)).isoformat()
        transaction_date = datetime.now().isoformat()
        
        cursor = self.db.conn.cursor()
        cursor.execute("""
            INSERT INTO transactions (book_id, member_id, transaction_type,
                                    transaction_date, due_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (book_id, member_id, 'borrow', transaction_date, due_date, 'active'))
        
        cursor.execute("""
            UPDATE books SET copies_available = copies_available - 1
            WHERE id = ?
        """, (book_id,))
        
        self.db.conn.commit()
        
        transaction_id = cursor.lastrowid
        return self.get_transaction(transaction_id)
    
    def return_book(self, transaction_id: int) -> Transaction:
        transaction = self.get_transaction(transaction_id)
        if not transaction:
            raise ValueError("Transaction not found")
        
        if transaction.status != 'active':
            raise ValueError("Transaction is already completed")
        
        if transaction.transaction_type != 'borrow':
            raise ValueError("Can only return borrowed books")
        
        return_date = datetime.now().isoformat()
        
        cursor = self.db.conn.cursor()
        cursor.execute("""
            UPDATE transactions SET return_date = ?, status = 'completed'
            WHERE id = ?
        """, (return_date, transaction_id))
        
        cursor.execute("""
            UPDATE books SET copies_available = copies_available + 1
            WHERE id = ?
        """, (transaction.book_id,))
        
        self.db.conn.commit()
        
        return self.get_transaction(transaction_id)
    
    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM transactions WHERE id = ?", (transaction_id,))
        row = cursor.fetchone()
        
        if row:
            return self._row_to_transaction(row)
        return None
    
    def get_active_borrows(self, member_id: int) -> List[Transaction]:
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT * FROM transactions 
            WHERE member_id = ? AND status = 'active' AND transaction_type = 'borrow'
            ORDER BY due_date
        """, (member_id,))
        rows = cursor.fetchall()
        
        return [self._row_to_transaction(row) for row in rows]
    
    def get_overdue_books(self) -> List[Transaction]:
        cursor = self.db.conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            SELECT * FROM transactions 
            WHERE status = 'active' AND transaction_type = 'borrow'
            AND due_date < ?
            ORDER BY due_date
        """, (now,))
        rows = cursor.fetchall()
        
        return [self._row_to_transaction(row) for row in rows]
    
    def update_member(self, member_id: int, name: Optional[str] = None,
                     email: Optional[str] = None, phone: Optional[str] = None,
                     address: Optional[str] = None, active: Optional[bool] = None) -> Optional[Member]:
        member = self.get_member(member_id)
        if not member:
            return None
        
        updates = []
        params = []
        
        if name is not None:
            if not name.strip():
                raise ValueError("Name cannot be empty")
            updates.append("name = ?")
            params.append(name)
        
        if email is not None:
            if not email.strip():
                raise ValueError("Email cannot be empty")
            updates.append("email = ?")
            params.append(email)
        
        if phone is not None:
            updates.append("phone = ?")
            params.append(phone)
        
        if address is not None:
            updates.append("address = ?")
            params.append(address)
        
        if active is not None:
            updates.append("active = ?")
            params.append(1 if active else 0)
        
        if not updates:
            return member
        
        params.append(member_id)
        
        cursor = self.db.conn.cursor()
        try:
            cursor.execute(
                f"UPDATE members SET {', '.join(updates)} WHERE id = ?",
                params
            )
            self.db.conn.commit()
            return self.get_member(member_id)
        except sqlite3.IntegrityError:
            raise ValueError("Email already exists")
    
    def delete_book(self, book_id: int) -> bool:
        book = self.get_book(book_id)
        if not book:
            return False
        
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE book_id = ? AND status = 'active'", (book_id,))
        active_transactions = cursor.fetchone()[0]
        
        if active_transactions > 0:
            raise ValueError("Cannot delete book with active transactions")
        
        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
        self.db.conn.commit()
        return True
    
    def get_popular_books(self, limit: int = 10) -> List[Book]:
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT b.*, COUNT(t.id) as borrow_count
            FROM books b
            LEFT JOIN transactions t ON b.id = t.book_id
            GROUP BY b.id
            ORDER BY borrow_count DESC, b.title
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [self._row_to_book(row) for row in rows]
    
    def get_member_activity(self, member_id: int) -> Dict:
        cursor = self.db.conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) FROM transactions 
            WHERE member_id = ? AND transaction_type = 'borrow'
        """, (member_id,))
        total_borrows = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM transactions 
            WHERE member_id = ? AND status = 'active' AND transaction_type = 'borrow'
        """, (member_id,))
        active_borrows = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM transactions 
            WHERE member_id = ? AND status = 'active' 
            AND transaction_type = 'borrow' AND due_date < ?
        """, (member_id, datetime.now().isoformat()))
        overdue_count = cursor.fetchone()[0]
        
        return {
            'total_borrows': total_borrows,
            'active_borrows': active_borrows,
            'overdue': overdue_count
        }
    
    def get_statistics(self) -> Dict:
        cursor = self.db.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM books")
        total_books = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM books WHERE copies_available > 0")
        available_books = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM members WHERE active = 1")
        active_members = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM transactions 
            WHERE status = 'active' AND transaction_type = 'borrow'
        """)
        active_borrows = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE status = 'active' AND due_date < ?", 
                      (datetime.now().isoformat(),))
        overdue = cursor.fetchone()[0]
        
        return {
            'total_books': total_books,
            'available_books': available_books,
            'active_members': active_members,
            'active_borrows': active_borrows,
            'overdue': overdue
        }


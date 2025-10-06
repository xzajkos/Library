from datetime import datetime, timedelta
from typing import List
from library import LibraryManager
from models import Book, Member, Transaction
from utils import format_date


class ReportGenerator:
    
    def __init__(self, library_manager: LibraryManager):
        self.library = library_manager
    
    def generate_books_report(self) -> str:
        books = self.library.search_books()
        report = "BOOKS CATALOG REPORT\n"
        report += "=" * 60 + "\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += f"Total books: {len(books)}\n\n"
        
        for book in books:
            report += f"ID: {book.id}\n"
            report += f"  ISBN: {book.isbn}\n"
            report += f"  Title: {book.title}\n"
            report += f"  Author: {book.author}\n"
            report += f"  Genre: {book.genre}\n"
            report += f"  Year: {book.year}\n"
            report += f"  Copies: {book.copies_available}/{book.copies_total}\n"
            report += "\n"
        
        return report
    
    def generate_members_report(self) -> str:
        members = self.library.get_all_members(active_only=True)
        report = "MEMBERS REPORT\n"
        report += "=" * 60 + "\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += f"Total active members: {len(members)}\n\n"
        
        for member in members:
            report += f"ID: {member.id}\n"
            report += f"  Name: {member.name}\n"
            report += f"  Email: {member.email}\n"
            report += f"  Phone: {member.phone}\n"
            report += f"  Membership Date: {format_date(member.membership_date)}\n"
            report += "\n"
        
        return report
    
    def generate_transactions_report(self, days: int = 30) -> str:
        cursor = self.library.db.conn.cursor()
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        cursor.execute("""
            SELECT * FROM transactions 
            WHERE transaction_date >= ?
            ORDER BY transaction_date DESC
        """, (cutoff_date,))
        
        rows = cursor.fetchall()
        
        def _row_to_transaction(row):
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
        
        transactions = [_row_to_transaction(row) for row in rows]
        
        report = f"TRANSACTIONS REPORT (Last {days} days)\n"
        report += "=" * 60 + "\n"
        report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += f"Total transactions: {len(transactions)}\n\n"
        
        for trans in transactions:
            report += f"ID: {trans.id}\n"
            report += f"  Book ID: {trans.book_id}\n"
            report += f"  Member ID: {trans.member_id}\n"
            report += f"  Type: {trans.transaction_type}\n"
            report += f"  Date: {format_date(trans.transaction_date)}\n"
            if trans.due_date:
                report += f"  Due Date: {format_date(trans.due_date)}\n"
            report += f"  Status: {trans.status}\n"
            report += "\n"
        
        return report
    
    def save_report(self, content: str, filename: str):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Report saved to {filename}")


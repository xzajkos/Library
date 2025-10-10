from datetime import datetime
from typing import Optional
from library import LibraryManager
from models import Book, Member, Transaction
from utils import format_date, validate_email, validate_isbn
from reports import ReportGenerator


class CLI:
    
    def __init__(self, library_manager: LibraryManager):
        self.library = library_manager
        self.report_gen = ReportGenerator(library_manager)
    
    def display_menu(self):
        print("\n" + "="*60)
        print("  LIBRARY MANAGEMENT SYSTEM")
        print("="*60)
        print("1. Add new book")
        print("2. Search books")
        print("3. Register new member")
        print("4. View all members")
        print("5. Borrow book")
        print("6. Return book")
        print("7. View member borrows")
        print("8. View overdue books")
        print("9. Update member")
        print("10. Delete book")
        print("11. View popular books")
        print("12. View member activity")
        print("13. Statistics")
        print("14. Generate reports")
        print("15. Exit")
        print("="*60)
    
    def display_book(self, book: Book):
        print(f"\nID: {book.id}")
        print(f"ISBN: {book.isbn}")
        print(f"Title: {book.title}")
        print(f"Author: {book.author}")
        print(f"Genre: {book.genre}")
        print(f"Year: {book.year}")
        print(f"Available: {book.copies_available}/{book.copies_total}")
    
    def display_books(self, books: list):
        if not books:
            print("\nNo books found.")
            return
        
        print(f"\n{'ID':<5} {'Title':<30} {'Author':<25} {'Available':<10}")
        print("-" * 75)
        for book in books:
            avail = f"{book.copies_available}/{book.copies_total}"
            print(f"{book.id:<5} {book.title[:28]:<30} {book.author[:23]:<25} {avail:<10}")
    
    def display_member(self, member: Member):
        print(f"\nID: {member.id}")
        print(f"Name: {member.name}")
        print(f"Email: {member.email}")
        print(f"Phone: {member.phone}")
        print(f"Address: {member.address}")
        print(f"Membership Date: {format_date(member.membership_date)}")
        print(f"Status: {'Active' if member.active else 'Inactive'}")
    
    def display_members(self, members: list):
        if not members:
            print("\nNo members found.")
            return
        
        print(f"\n{'ID':<5} {'Name':<30} {'Email':<30} {'Status':<10}")
        print("-" * 80)
        for member in members:
            status = "Active" if member.active else "Inactive"
            print(f"{member.id:<5} {member.name[:28]:<30} {member.email[:28]:<30} {status:<10}")
    
    def display_transaction(self, transaction: Transaction):
        print(f"\nTransaction ID: {transaction.id}")
        print(f"Book ID: {transaction.book_id}")
        print(f"Member ID: {transaction.member_id}")
        print(f"Type: {transaction.transaction_type}")
        print(f"Date: {format_date(transaction.transaction_date)}")
        if transaction.due_date:
            print(f"Due Date: {format_date(transaction.due_date)}")
        if transaction.return_date:
            print(f"Return Date: {format_date(transaction.return_date)}")
        print(f"Status: {transaction.status}")
    
    def add_book(self):
        print("\n--- Add New Book ---")
        isbn = input("ISBN: ").strip()
        if not validate_isbn(isbn):
            print("Warning: ISBN format may be invalid")
        
        title = input("Title: ").strip()
        if not title:
            print("Error: Title cannot be empty!")
            return
        
        author = input("Author: ").strip()
        if not author:
            print("Error: Author cannot be empty!")
            return
        
        genre = input("Genre: ").strip() or "General"
        
        try:
            year = int(input("Year: ").strip())
        except ValueError:
            print("Error: Invalid year!")
            return
        
        try:
            copies = int(input("Number of copies (default 1): ").strip() or "1")
        except ValueError:
            copies = 1
        
        try:
            book = self.library.add_book(isbn, title, author, genre, year, copies)
            print(f"\nBook '{book.title}' added successfully (ID: {book.id})")
        except ValueError as e:
            print(f"\nError: {e}")
    
    def search_books(self):
        print("\n--- Search Books ---")
        print("Leave fields empty to skip filters")
        
        title = input("Title (partial match): ").strip() or None
        author = input("Author (partial match): ").strip() or None
        genre = input("Genre (exact match): ").strip() or None
        
        available_only_input = input("Show only available books? (y/n): ").strip().lower()
        available_only = available_only_input == 'y'
        
        books = self.library.search_books(title, author, genre, available_only)
        self.display_books(books)
    
    def register_member(self):
        print("\n--- Register New Member ---")
        name = input("Name: ").strip()
        if not name:
            print("Error: Name cannot be empty!")
            return
        
        email = input("Email: ").strip()
        if not email or not validate_email(email):
            print("Error: Invalid email address!")
            return
        
        phone = input("Phone: ").strip()
        address = input("Address: ").strip()
        
        try:
            member = self.library.register_member(name, email, phone, address)
            print(f"\nMember '{member.name}' registered successfully (ID: {member.id})")
        except ValueError as e:
            print(f"\nError: {e}")
    
    def view_members(self):
        print("\n--- All Members ---")
        members = self.library.get_all_members(active_only=True)
        self.display_members(members)
    
    def borrow_book(self):
        print("\n--- Borrow Book ---")
        try:
            book_id = int(input("Book ID: ").strip())
        except ValueError:
            print("Error: Invalid book ID!")
            return
        
        try:
            member_id = int(input("Member ID: ").strip())
        except ValueError:
            print("Error: Invalid member ID!")
            return
        
        try:
            transaction = self.library.borrow_book(book_id, member_id)
            print(f"\nBook borrowed successfully!")
            self.display_transaction(transaction)
        except ValueError as e:
            print(f"\nError: {e}")
    
    def return_book(self):
        print("\n--- Return Book ---")
        try:
            transaction_id = int(input("Transaction ID: ").strip())
        except ValueError:
            print("Error: Invalid transaction ID!")
            return
        
        try:
            transaction = self.library.return_book(transaction_id)
            print(f"\nBook returned successfully!")
            self.display_transaction(transaction)
        except ValueError as e:
            print(f"\nError: {e}")
    
    def view_member_borrows(self):
        print("\n--- Member Borrows ---")
        try:
            member_id = int(input("Member ID: ").strip())
        except ValueError:
            print("Error: Invalid member ID!")
            return
        
        borrows = self.library.get_active_borrows(member_id)
        if not borrows:
            print("\nNo active borrows found.")
            return
        
        print(f"\nActive borrows for member {member_id}:")
        for borrow in borrows:
            self.display_transaction(borrow)
    
    def view_overdue(self):
        print("\n--- Overdue Books ---")
        overdue = self.library.get_overdue_books()
        if not overdue:
            print("\nNo overdue books.")
            return
        
        print(f"\nFound {len(overdue)} overdue book(s):")
        for transaction in overdue:
            self.display_transaction(transaction)
    
    def show_statistics(self):
        stats = self.library.get_statistics()
        print("\n" + "="*60)
        print("  STATISTICS")
        print("="*60)
        print(f"Total books: {stats['total_books']}")
        print(f"Available books: {stats['available_books']}")
        print(f"Active members: {stats['active_members']}")
        print(f"Active borrows: {stats['active_borrows']}")
        print(f"Overdue books: {stats['overdue']}")
        print("="*60)
    
    def update_member(self):
        print("\n--- Update Member ---")
        try:
            member_id = int(input("Member ID: ").strip())
        except ValueError:
            print("Error: Invalid member ID!")
            return
        
        member = self.library.get_member(member_id)
        if not member:
            print("Member not found!")
            return
        
        self.display_member(member)
        print("\nLeave fields empty to keep current values.")
        
        name = input(f"Name [{member.name}]: ").strip()
        email = input(f"Email [{member.email}]: ").strip()
        phone = input(f"Phone [{member.phone}]: ").strip()
        address = input(f"Address [{member.address}]: ").strip()
        
        active_input = input(f"Active? (y/n) [{'y' if member.active else 'n'}]: ").strip().lower()
        active = None
        if active_input:
            active = active_input == 'y'
        
        try:
            updated = self.library.update_member(
                member_id,
                name if name else None,
                email if email else None,
                phone if phone else None,
                address if address else None,
                active
            )
            if updated:
                print("\nMember updated successfully!")
                self.display_member(updated)
        except ValueError as e:
            print(f"\nError: {e}")
    
    def delete_book(self):
        print("\n--- Delete Book ---")
        try:
            book_id = int(input("Book ID: ").strip())
        except ValueError:
            print("Error: Invalid book ID!")
            return
        
        book = self.library.get_book(book_id)
        if not book:
            print("Book not found!")
            return
        
        self.display_book(book)
        confirm = input(f"\nAre you sure you want to delete this book? (y/n): ").strip().lower()
        
        if confirm == 'y':
            try:
                if self.library.delete_book(book_id):
                    print("\nBook deleted successfully!")
                else:
                    print("\nError: Could not delete book!")
            except ValueError as e:
                print(f"\nError: {e}")
        else:
            print("Deletion cancelled.")
    
    def view_popular_books(self):
        print("\n--- Popular Books ---")
        try:
            limit = int(input("Number of books to show (default 10): ").strip() or "10")
        except ValueError:
            limit = 10
        
        books = self.library.get_popular_books(limit)
        if not books:
            print("\nNo books found.")
            return
        
        print(f"\nTop {len(books)} most borrowed books:")
        self.display_books(books)
    
    def view_member_activity(self):
        print("\n--- Member Activity ---")
        try:
            member_id = int(input("Member ID: ").strip())
        except ValueError:
            print("Error: Invalid member ID!")
            return
        
        member = self.library.get_member(member_id)
        if not member:
            print("Member not found!")
            return
        
        activity = self.library.get_member_activity(member_id)
        print(f"\nActivity for {member.name}:")
        print(f"Total borrows: {activity['total_borrows']}")
        print(f"Active borrows: {activity['active_borrows']}")
        print(f"Overdue books: {activity['overdue']}")
    
    def generate_reports(self):
        print("\n--- Generate Reports ---")
        print("1. Books catalog report")
        print("2. Members report")
        print("3. Transactions report")
        
        choice = input("Select report type: ").strip()
        
        if choice == '1':
            report = self.report_gen.generate_books_report()
            filename = f"books_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            self.report_gen.save_report(report, filename)
        elif choice == '2':
            report = self.report_gen.generate_members_report()
            filename = f"members_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            self.report_gen.save_report(report, filename)
        elif choice == '3':
            try:
                days = int(input("Number of days (default 30): ").strip() or "30")
            except ValueError:
                days = 30
            report = self.report_gen.generate_transactions_report(days)
            filename = f"transactions_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            self.report_gen.save_report(report, filename)
        else:
            print("Invalid option!")
    
    def run(self):
        while True:
            self.display_menu()
            choice = input("\nSelect option: ").strip()
            
            if choice == '1':
                self.add_book()
            elif choice == '2':
                self.search_books()
            elif choice == '3':
                self.register_member()
            elif choice == '4':
                self.view_members()
            elif choice == '5':
                self.borrow_book()
            elif choice == '6':
                self.return_book()
            elif choice == '7':
                self.view_member_borrows()
            elif choice == '8':
                self.view_overdue()
            elif choice == '9':
                self.update_member()
            elif choice == '10':
                self.delete_book()
            elif choice == '11':
                self.view_popular_books()
            elif choice == '12':
                self.view_member_activity()
            elif choice == '13':
                self.show_statistics()
            elif choice == '14':
                self.generate_reports()
            elif choice == '15':
                print("\nGoodbye!")
                break
            else:
                print("\nInvalid option! Try again.")
            
            input("\nPress Enter to continue...")


# Library Management System

A comprehensive library management system built with Python and SQLite.

## Features

- Book catalog management with ISBN tracking
- Member registration and management
- Book borrowing and returning system
- Transaction history tracking
- Advanced search and filtering capabilities
- Overdue book tracking and notifications
- Popular books analytics
- Member activity monitoring
- Comprehensive statistics and reports
- Export functionality for reports

## Requirements

- Python 3.8+
- SQLite3 (included with Python)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Project Structure

```
librarysystem/
├── main.py              # Application entry point
├── database.py          # Database connection and schema
├── models.py            # Data models
├── library.py           # Core business logic
├── cli.py               # Command-line interface
├── utils.py             # Utility functions
├── reports.py           # Report generation
└── requirements.txt     # Dependencies
```

## Database Schema

The system uses three main tables:
- **books**: Stores book information including ISBN, title, author, genre, and availability
- **members**: Manages library members with contact information and membership status
- **transactions**: Tracks all borrowing and returning activities

## Features in Detail

### Book Management
- Add books with ISBN validation
- Search by title, author, or genre
- Track available copies
- Delete books (with safety checks)

### Member Management
- Register new members
- Update member information
- Activate/deactivate members
- View member activity

### Borrowing System
- Borrow books with automatic due date calculation
- Return books with transaction completion
- Track active borrows per member
- Maximum borrow limit enforcement
- Overdue book detection

### Analytics
- Popular books ranking
- Member activity statistics
- Library-wide statistics
- Transaction reports

### Reports
- Books catalog export
- Members list export
- Transaction history reports
- Customizable date ranges


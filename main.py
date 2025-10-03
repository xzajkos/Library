from database import Database
from library import LibraryManager
from cli import CLI


def main():
    print("Initializing Library Management System...")
    
    db = Database("library.db")
    library_manager = LibraryManager(db)
    cli = CLI(library_manager)
    
    try:
        cli.run()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
    finally:
        db.close()
        print("Database connection closed.")


if __name__ == "__main__":
    main()


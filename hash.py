# Simple Hash Table using Division Method and Linear Probing

SIZE = 10  # Increased size for better demonstration
table = [None] * SIZE  # create empty hash table


def hash_function(key):
    """Computes the index for a given key."""
    return key % SIZE


def insert(key):
    """Inserts a key using linear probing."""
    index = hash_function(key)
    start = index

    # Probe for an empty slot
    while table[index] is not None:
        if table[index] == key:
            print(f"Key {key} already exists!")
            return
        index = (index + 1) % SIZE
        if index == start:
            print("Hash table is full!")
            return
            
    table[index] = key
    print(f"Inserted {key} at index {index}")


def search(key):
    """Searches for a key using linear probing."""
    index = hash_function(key)
    start = index

    while table[index] is not None:
        if table[index] == key:
            print(f"Found {key} at index {index}")
            return index # Return the index so it can be used
        index = (index + 1) % SIZE
        if index == start:
            break # Cycled through the table
            
    print(f"Key {key} not found!")
    return None # Return None if not found


def delete(key):
    """Deletes a key and re-hashes the subsequent cluster to fix the chain."""
    index = hash_function(key)
    start = index

    # --- Step 1: Find the key to be deleted ---
    while table[index] is not None:
        if table[index] == key:
            # Found the key. Delete it and start the re-hashing process.
            table[index] = None
            print(f"Deleted {key} from index {index}.")
            
            # --- Step 2: Re-hash all subsequent items in the same cluster ---
            print("--- Fixing collision chain... ---")
            next_index = (index + 1) % SIZE
            
            while table[next_index] is not None:
                key_to_rehash = table[next_index]
                
                # Remove the key from its old spot
                table[next_index] = None
                
                # Re-insert the key to place it in the correct new slot.
                # The regular insert function handles this perfectly.
                print(f"Re-hashing key '{key_to_rehash}'...")
                insert(key_to_rehash)
                
                # Move to the next item in the original cluster
                next_index = (next_index + 1) % SIZE
            
            print("--- Chain fixed. ---")
            return # Deletion and fixing is complete

        index = (index + 1) % SIZE
        if index == start:
            break # Cycled through the entire table

    print(f"Key '{key}' not found!")


def display():
    """Prints the current state of the hash table."""
    print("\nHash Table:")
    for i in range(SIZE):
        print(f"Index {i}: {table[i]}")
    print()


# --- Menu ---
def main():
    while True:
        print("------ MENU ------")
        print("1. Insert")
        print("2. Search")
        print("3. Delete")
        print("4. Display")
        print("5. Exit")
        ch = input("Enter your choice: ")

        if ch == '1':
            try:
                key = int(input("Enter key to insert: "))
                insert(key)
            except ValueError:
                print("Invalid input. Please enter an integer.")

        elif ch == '2':
            try:
                key = int(input("Enter key to search: "))
                search(key)
            except ValueError:
                print("Invalid input. Please enter an integer.")

        elif ch == '3':
            try:
                key = int(input("Enter key to delete: "))
                delete(key)
            except ValueError:
                print("Invalid input. Please enter an integer.")

        elif ch == '4':
            display()

        elif ch == '5':
            print("Exiting...")
            break

        else:
            print("Invalid choice. Try again.")

# Run the main program
if __name__ == "__main__":
    main()
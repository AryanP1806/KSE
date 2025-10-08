size = 10
hash_table = [[] for _ in range(size)]

def hash_function(key):
    return key % size

def insert(key, value):
    i = hash_function(key)
    for k in hash_table[i]:
        if k[0] == key:
            k[1] = value
            print("Value updated.")
            return
    hash_table[i].append([key, value])
    print("Value inserted.")

def display():
    for i in range(size):
        print(f"index {i}: {hash_table[i]}")

while True:
    print("\n-- Chaining Menu --")
    print("1. Insert")
    print("2. Search")
    print("3. Delete")
    print("4. Display")
    print("5. Exit")
    choice = int(input("Enter your choice: "))

    if choice == 1:
        print("Inserting element:")
        key = int(input("Enter key: "))
        value = input("Enter value: ")
        insert(key, value)
    elif choice == 2:
        print("Searching element:")
        key = int(input("Enter key to search: "))
        i = hash_function(key)
        found = False
        for k in hash_table[i]:
            if k[0] == key:
                print(f"Found key {key} with value: {k[1]}")
                found = True
                break
        if not found:
            print("Key not found.")
    elif choice == 3:
        print("Deleting element:")
        key = int(input("Enter key to delete: "))
        i = hash_function(key)
        for index, k in enumerate(hash_table[i]):
            if k[0] == key:
                del hash_table[i][index]
                print("Key deleted.")
                break
        else:
            print("Key not found.")
    elif choice == 4:
        print("Displaying hash table:")
        display()
    elif choice == 5:
        print("Exiting code.")
        break
    else:
        print("Invalid choice.")

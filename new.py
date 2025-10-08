def hash(key, m):
    print(key% m)
    return key% m
def insert():
    k =  int(input("Enter the element to append\n>"))
    start = hash(k,len(table))
    for i in range(len(table)):
        # idx = (start+1)% len(table)
        if table[start] is None:
            table[start] = k
            print("Key is inserted at location ", start)
            
            return

def display():
    print("Idx:Value")
    for i,v in enumerate(table):
        print(f"{i}:{v}")
def Search():
    pass
def Delete():
    pass


table = []
size = int(input("Enter Size of table"))
for i in range(size):
    table.append(None)

while True:
    print('''
Hash Table
1. Insert Value
2. Display Value
3. Search Value
4. Delete Value
5. Exit         ''')
    a = int(input(">"))
    match(a):
        case 1:
            insert()
            print(table)
        case 2:
            display()
        case 3:
            Search()
        case 4:
            Delete()
        case 5:
            break
        
    
    
list = ["Aryan", "sebastin", "Lorenzo", "Vettel", "Hamilton"]

def add():
    a = input("Enter Event name\n>")
    try:
        n = int(input("Enter Event number\n>"))
    except Exception:
        n = len(list)
    list.insert(n,a)

def display():
    for i, algo_name in enumerate(list,1):
        print(f"Event {i} : {algo_name}")


def cancel():
    for i, algo_name in enumerate(list,1):
        print(f"Event {i} : {algo_name}")
    n = int(input("Enter Event number\n>"))
    list.pop(n+1)

def process_event():
    if list:
        c = list.pop(0)
        print("Event processed", c)

while True:
    n = int(input("Enter a number\n1. Add\n2. Cancel\n3.Display\n4. Process\n>"))
    match(n):
        case 1:
            add()
        case 2:
            cancel()
        case 3:
            display()
        case 4:
            process_event()
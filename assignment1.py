lib = {
    'Aryan': ['dm','ds','dsa'],
    'Om': ['dm','oops','dsa'],
    'Umesh': ['oops','ds','m3'],
    'Aditya':['ds','dsa'],
    'Ibrahim': [],
    'Farhan': [],
    'Narendra': ['uhv','eg','m3'],
    'Joseph stalin': ['dm','chem','dsa'],
    'Kholi': ['oops','ds','dsa'],
    'Hitler':['ds','physics','arts'],
    'Bhim': ['dsa'],
    'Freedy': []
}

total_bks = int(0)
for name, books in lib.items():
    print(name, 'has borrowed', len(books), 'books:'," ".join(books))
    total_bks += len(books)

print('Total memebers ' + str(len(lib)))
print("Total Books:",total_bks,'\n'+"Average:" , (total_bks/len(lib)))
print("\n\nTotal students who didnt borrow book")
for name,book in lib.items():
    if len(book) == 0:
        print(name)
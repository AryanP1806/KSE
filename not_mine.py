lib={"om":["dm","java","hv"],
    "varad":["ds,java,hv"],
    "umesh":["ds,dm,java,python"],
    "aryan":["ds,dm,java,python"],
    "aditya":["0"]}

for name,book in lib.items():
    print(name, "has borrowed"," ".join(book))

print("Members who borrowed books is ",len(lib))


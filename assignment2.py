def linear_search(ids, target):
    index = 0
    for id in ids:
        index += 1
        if id == target:
            return True, (index -1)
    return False, index



def binary_search(ids, target):
    ids.sort()
    l = 0
    h = len(ids) - 1

    while l <= h:
        m = (l + h) // 2  
        if ids[m] == target:
            return True
        elif ids[m] > target:
            h = m - 1
        else:
            l = m + 1
    return False

id = [1,53,63,62,61, 67]
a = int(input("Enter the id to search\n>"))

n = int(input("What to do\n1. Linear\n2. Binary\n>"))
s = False
i = 0

match n:
    case 1:        
        s,i = linear_search(id, a)
        
    case 2:
        s = binary_search(id, a)


if s == True:
    print(f"{a} was found in the list at {i}")
else :
    print(f"{a} was not found in the list")

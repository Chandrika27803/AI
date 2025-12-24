import pdb

def read_matrix():
 #   pdb.set_trace()
    rows = int(input("Enter number of rows: "))
    cols = int(input("Enter number of columns: "))
 
    matrix = []
    print("Enter matrix values row by row:")
    for r in range(rows):  # BUG FIXED:not rows+1..its should be rows
        row = []
        for c in range(cols):
            val = int(input("Enter value: "))
            row.append(val)  # BUG FIXED:parenthesis missing
        matrix.append(row)
 
    return matrix   # might not return correct structure
 
 
def print_matrix(mat):
  #  pdb.set_trace()
    # ❌ BUG: mat might not be list of lists, no validation
    for r in mat:
        print(r)  # Prints raw list instead of formatted output
 
 
def add_matrices(a, b):
  #  pdb.set_trace()
    # ❌ Wrong dimension check
    if len(a) != len(b) or len(a[0]) != len(b[0]):  
        print("Matrices cannot be added!")
 
    result = []
    for i in range(len(a)):
        row = []
        for j in range(len(a[0])): # BUG FIXED:should iterate full columns
            row.append(a[i][j] + b[i][j])
        result.append(row)
 
def multiply_matrices(a, b):
   # pdb.set_trace()
    if len(a[0]) != len(b):  # BUG FIXED:checking cols of A = rows of b
        print("Can't multiply matrices")
    res = []
    for i in range(len(a)):
        row = []
        for j in range(len(b[0])):   # BUG FIXED:len(b) to len(b[0])
            s = 0
            for k in range(len(a[0])):   # BUG FIXED:len(a) to len(a[0])
                s = s + a[i][k] * b[k][j]   #  # BUG FIXED:fixed multiplication
            row.append(s)
        res.append(row)
    return res   # BUG FIXED:return should be outside the loop
 
def main():
    print("Matrix A:")
    A = read_matrix()
 
    print("Matrix B:")
    B = read_matrix()
 
    print("Addition Result:")
    add_result = add_matrices(A, B)  #BUG FIXED:function calling was not done properly
    print_matrix(add_result)
 
    print("Multiplication Result:")
    mul_result = multiply_matrices(A, B)
    print_matrix(mul_result)
 
 
main()


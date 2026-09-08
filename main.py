from app.agents.debugger import debug_code

def main():

    problem = "The program should calculate the average of a list of numbers."

    code = """def calculate_average(numbers):

    total = 0

    for number in numbers:

        total += number

    return total / len(numbers)

print(calculate_average([]))

"""

    result = debug_code(code, problem)

    print("\n===== DEBUGGING RESULT =====\n")

    print(result)

if __name__ == "__main__":

    main()
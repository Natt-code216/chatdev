# main.py
'''
This is the main file of the command-line calculator application.
It prompts the user for two numbers and an operator, then prints the result.
'''
def get_number(prompt):
    """
    Prompts the user for a number and returns it as a float.
    If the input is not a valid number, it will keep prompting the user.
    """
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a number.")
        except EOFError:
            print("No input available. Exiting the program.")
            exit()
def get_operator(prompt):
    """
    Prompts the user for an operator and returns it.
    If the input is not one of the allowed operators, it will keep prompting the user.
    """
    while True:
        operator = input(prompt)
        if operator in ['+', '-', '*', '/']:
            return operator
        else:
            print("Invalid operator. Please enter +, -, *, or /.")
def calculate(num1, num2, operator):
    """
    Performs the calculation based on the operator.
    Returns the result of the calculation.
    """
    if operator == '+':
        return num1 + num2
    elif operator == '-':
        return num1 - num2
    elif operator == '*':
        return num1 * num2
    elif operator == '/':
        if num2 != 0:
            return num1 / num2
        else:
            return "Error: Division by zero"
def main():
    """
    The main function of the command-line calculator.
    It prompts the user for two numbers and an operator, then prints the result.
    """
    print("Welcome to the command-line calculator.")
    num1 = get_number("Enter the first number: ")
    num2 = get_number("Enter the second number: ")
    operator = get_operator("Enter the operator (+, -, *, /): ")
    result = calculate(num1, num2, operator)
    print(f"Result: {result}")
if __name__ == "__main__":
    main()
# calculator.py
'''
This file contains the Calculator class, which handles the logic for the calculator.
It includes methods for getting user input, performing calculations, and displaying results.
'''
import tkinter as tk
class Calculator:
    def __init__(self, root):
        self.root = root
        # Create input fields for the numbers and operator
        self.num1_label = tk.Label(root, text="Enter first number:")
        self.num1_label.pack()
        self.num1_entry = tk.Entry(root)
        self.num1_entry.pack()
        self.num2_label = tk.Label(root, text="Enter second number:")
        self.num2_label.pack()
        self.num2_entry = tk.Entry(root)
        self.num2_entry.pack()
        self.operator_label = tk.Label(root, text="Enter operator (+, -, *, /):")
        self.operator_label.pack()
        self.operator_entry = tk.Entry(root)
        self.operator_entry.pack()
        # Create a button to perform the calculation
        self.calculate_button = tk.Button(root, text="Calculate", command=self.calculate)
        self.calculate_button.pack()
        # Create a label to display the result
        self.result_label = tk.Label(root, text="")
        self.result_label.pack()
    def calculate(self):
        # Get the input values
        num1 = float(self.num1_entry.get())
        num2 = float(self.num2_entry.get())
        operator = self.operator_entry.get()
        # Perform the calculation based on the operator
        if operator == "+":
            result = num1 + num2
        elif operator == "-":
            result = num1 - num2
        elif operator == "*":
            result = num1 * num2
        elif operator == "/":
            if num2 != 0:
                result = num1 / num2
            else:
                result = "Error: Division by zero"
        else:
            result = "Error: Invalid operator"
        # Display the result
        self.result_label.config(text=f"Result: {result}")
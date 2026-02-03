# Getting Started with Python

## Introduction to Python
Python is a high-level, interpreted programming language known for its simplicity and readability. Created by Guido van Rossum and first released in 1991, Python has become one of the most popular programming languages in the world.

## Key Features
- **Easy to Learn**: Python's syntax is clear and intuitive, making it an excellent language for beginners.
- **Versatile**: From web development to data science, Python can be used for almost any programming task.
- **Large Standard Library**: Python comes with a comprehensive standard library that supports many common programming tasks.
- **Cross-Platform**: Python runs on Windows, macOS, Linux, and many other platforms.

## Installing Python
To install Python on your system:

1. Visit the official Python website at python.org
2. Download the latest version for your operating system
3. Run the installer and follow the installation wizard
4. Make sure to check "Add Python to PATH" during installation

## Your First Python Program
Here's a simple "Hello, World!" program in Python:

```python
print("Hello, World!")
```

Save this in a file called `hello.py` and run it using:
```bash
python hello.py
```

## Python Data Types
Python has several built-in data types:

### Numbers
- Integers: `x = 10`
- Floats: `y = 3.14`
- Complex: `z = 1 + 2j`

### Strings
Strings are sequences of characters:
```python
name = "Python"
message = 'Learning Python is fun!'
```

### Lists
Lists are ordered, mutable collections:
```python
fruits = ["apple", "banana", "cherry"]
numbers = [1, 2, 3, 4, 5]
```

### Dictionaries
Dictionaries store key-value pairs:
```python
person = {
    "name": "Alice",
    "age": 30,
    "city": "New York"
}
```

## Control Flow
Python uses indentation to define code blocks.

### If Statements
```python
age = 18
if age >= 18:
    print("You are an adult")
else:
    print("You are a minor")
```

### Loops
For loops iterate over sequences:
```python
for i in range(5):
    print(i)
```

While loops continue until a condition is false:
```python
count = 0
while count < 5:
    print(count)
    count += 1
```

## Functions
Functions are defined using the `def` keyword:
```python
def greet(name):
    return f"Hello, {name}!"

message = greet("Alice")
print(message)
```

## Modules and Packages
Python's functionality can be extended with modules:
```python
import math
print(math.pi)

from datetime import datetime
now = datetime.now()
print(now)
```

## Next Steps
- Learn about object-oriented programming in Python
- Explore popular Python frameworks like Django and Flask
- Try data science with NumPy and Pandas
- Build automation scripts

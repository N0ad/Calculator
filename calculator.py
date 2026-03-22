import math
import re
import os


# Dictionary of operations and functions
OPERATIONS_DICT = {
    "+": lambda x, y: plus(x, y),
    "-": lambda x, y: minus(x, y),
    "*": lambda x, y: mult(x, y),
    "/": lambda x, y: devide(x, y),
    "^": lambda x, y: exponentiation(x, y),
    "sqrt": lambda x: sqrt(x),
    "ln": lambda x: ln(x),
    "div": lambda x, y: div(x, y),
    "mod": lambda x, y: mod(x, y)
}
# List of types of formula elements
PARSE_TYPES = [
    ("NUMBER", r"\d+(\.\d+)?"),
    ("FUNC",   r"sqrt|ln"),
    ("OP",     r"\+|\-|\*|\/|\^|div|mod")
]
# Dictionary of operation priorities
PRIORITY = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
    "^": 3,
    "div": 2,
    "mod": 2
}
# Dictionary of error codes
ERROR_CODES = {
    0: "Correct finish.",
    1: "Incorrect brackets.",
    2: "Division by zero.",
    3: "The square root of a negative number.",
    4: "Incorrect data in a string.",
    5: "The logarithm is not defined.",
    6: "There is no number after the function",
    7: "Two operations in a row.",
    8: "There is no number before the operation",
    9: "Error of calculation.",
    10: "Negative number in function for non-negative numbers."
}
# Information block template
INFO = [
    "CALCULATOR",
    "Available operations: +, -, /, *, ^, div, mod, ln, sqrt",
    "Avaliable commands: exit, clear",
    "Enter the formula or command:"
]


# Swap elements
def swap(a, b):
    c = a
    a = b
    b = c
    return a, b


def plus(x, y):
    return x + y, 0


def minus(x, y):
    return x - y, 0


def mult(x, y):
    return x * y, 0


def exponentiation(x, y):
    return x ** y, 0


def sqrt(x):
    if x < 0:
        return None, 3
    return math.sqrt(x), 0


def ln(x):
    if x <= 0:
        return None, 5
    return math.log(x), 0


def devide(x, y):
    if y == 0:
        return None, 2
    return x / y, 0


def div(x, y):
    if y == 0:
        return None, 2
    return x // y, 0


def mod(x, y):
    if y == 0:
        return None, 2
    return x % y, 0


# Replacing commas with dots and removing spaces
def replace_comma(string):
    string = string.replace(",", ".")
    return string.replace(" ", "")


# Replacing constants pi and e with numbers
# Substitution * when multiplying a number or parenthesis by a constant
def replace_constants(string):
    const_indx = 1000000
    while "pi" in string:
        const_indx = string.find("pi")
        if (
            const_indx < (len(string) - 2)
            and (
                string[const_indx+2].isdigit()
                or string[const_indx+2] == "("
            )
        ):
            string = string.replace("pi", "pi*", 1)
        if (
            const_indx > 0
            and (
                string[const_indx-1].isdigit()
                or string[const_indx-1] == ")"
            )
        ):
            string = string.replace("pi", "*pi", 1)
        string = string.replace("pi", str(math.pi))

    const_indx = 1000000
    while "e" in string:
        const_indx = string.find("e")
        if (
            const_indx < (len(string) - 1)
            and (
                string[const_indx+1].isdigit()
                or string[const_indx+1] == "("
            )
        ):
            string = string.replace("e", "e*", 1)
        if (
            const_indx > 0
            and (
                string[const_indx-1].isdigit()
                or string[const_indx-1] == ")"
            )
        ):
            string = string.replace("e", "*e", 1)
        string = string.replace("e", str(math.e))
    return string


# Checking the correctness of the sequence and the closeness of the brackets
# Substitution of * when multiplying a number by parentheses
def check_brackets(string):
    if not ("(" in string or ")" in string):
        return string, 0

    bracket_levels = []
    level = 0

    for i in range(len(string)):
        if string[i] == "(":
            level += 1
            bracket_levels.append(level)

        if string[i] == ")":
            bracket_levels.append(level)
            level -= 1

    if bracket_levels[-1] != 1 or len(bracket_levels) % 2 == 1:
        return None, 1
    if bracket_levels[0] != bracket_levels[-1] or min(bracket_levels) < 0:
        return None, 1

    i = 0
    while i < len(string):
        if i > 0 and string[i] == "(" and string[i-1].isdigit():
            string = string[:i] + "*" + string[i:]

        if (
            i < (len(string) - 1)
            and string[i] == ")"
            and string[i+1].isdigit()
        ):
            string = string[:i + 1] + "*" + string[i + 1:]

        i += 1

    return string, 0


# Search for the first closed brackets with minimal nesting
def find_brackets(string):
    if not ("(" in string):
        return -1, ""

    bracket_levels = []
    level = 0

    for i in range(len(string)):
        if string[i] == "(":
            if level == 0:
                open_bracket = i
            level += 1
            bracket_levels.append(level)

        if string[i] == ")":
            bracket_levels.append(level)
            level -= 1

            if level == 0:
                close_bracket = i
                break

    return open_bracket, string[open_bracket+1: close_bracket]


# Preprocessing a string with a formula
def prepare_string(string):
    string = replace_comma(string)
    string, err_code = check_brackets(string)
    if err_code != 0:
        return None, err_code
    string = replace_constants(string)
    return string, 0


# Converting a string into a sequence of numbers, operations, functions
def parse_string(string):
    tokens = []
    i = 0
    prev_i = -1

    while i < len(string):
        for token_type, name in PARSE_TYPES:
            match = re.match(name, string[i:])
            if match:
                tokens.append((token_type, match.group()))
                i += len(match.group())
                break

        if prev_i == i:
            return None, 4
        prev_i = i
    return tokens, 0


# Calculating a formula in a row with recursive calculation of parentheses
def calculate_string(string):
    while 1:
        open_bracket, inner_string = find_brackets(string)
        if open_bracket != -1:
            prev = string[:open_bracket]
            nxt = string[open_bracket + len(inner_string) + 2:]
            res_string, err_code = calculate_string(inner_string)
            if err_code != 0:
                return None, err_code
            string = prev + str(res_string) + nxt
        else:
            break

    tokens, err_code = parse_string(string)
    if err_code != 0:
        return None, err_code

    tokens, err_code = calculate_functions(tokens)
    if err_code != 0:
        return None, err_code

    tokens, err_code = calculate_operations(tokens)
    if err_code != 0:
        return None, err_code

    if len(tokens) != 1 or tokens[0][0] != "NUMBER":
        return None, 9

    return tokens[0][1], 0


# Calculating functions from the following number
def calculate_functions(tokens):
    i = 0
    while i < len(tokens):
        if tokens[i][0] == "FUNC":
            if tokens[i+1][0] != "NUMBER":
                return None, 6

            x = float(tokens[i+1][1])
            res, err_code = OPERATIONS_DICT[tokens[i][1]](x)
            if err_code != 0:
                return None, err_code

            tokens[i:i+2] = [("NUMBER", str(res))]
        else:
            i += 1
    return tokens, 0


# Treatment of unary minuses and their reduction
# It is used only in operations,
# because sqrt and ln are not defined on negative numbers
def unary_minus(tokens):
    i = 0
    while i < len(tokens):
        if tokens[i][0] == "NUMBER":
            break
        if tokens[i][0] == "OP":
            if tokens[i][1] == "-":
                i += 1
            else:
                return None, 7
    multiplier = 0 - 1 * (i % 2) + 1 * ((i + 1) % 2)
    tokens[0:i+1] = [("NUMBER", str(multiplier * float(tokens[i][1])))]
    return tokens, 0


# Calculating operations from the previous and following number
def calculate_operations(tokens):
    if tokens[0][0] == "OP" and tokens[0][1] != "-":
        return None, 8

    if tokens[0][1] == "-":
        tokens[0:1] = [("NUMBER", "0"), ("OP", "-")]

    priority = 3
    while priority > 0:
        i = 0
        while i < len(tokens):
            if tokens[i][0] == "OP" and PRIORITY[tokens[i][1]] == priority:
                if tokens[i+1][0] != "NUMBER" and i < len(tokens):
                    if tokens[i+1][1] == "-" and i < len(tokens) - 1:
                        tokens[i+1:], err_code = unary_minus(tokens[i+1:])
                        if err_code != 0:
                            return None, err_code
                    else:
                        return None, 7

                if tokens[i-1][0] != "NUMBER" and i > 0:
                    return None, 8

                x = float(tokens[i-1][1])
                y = float(tokens[i+1][1])
                res, err_code = OPERATIONS_DICT[tokens[i][1]](x, y)
                if err_code != 0:
                    return None, err_code

                tokens[i-1:i+2] = [("NUMBER", str(res))]
                i -= 1
            else:
                i += 1

        priority -= 1

    return tokens, 0


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


# Updating information on the screen
def update_screen(history):
    clear_screen()

    for line in INFO:
        print(line)

    for line in history:
        print(line)


def main():
    history = ["\033[33m0\033[0m"]

    while 1:
        update_screen(history)

        string = input("> ")
        history.append("> " + string)

        if string == "exit":
            break

        if string == "clear":
            history = ["\033[33m0\033[0m"]
            continue

        string, err_code = prepare_string(string)

        if err_code != 0:
            history.append("\033[31m" + ERROR_CODES[err_code] + "\033[0m")
            continue

        string, err_code = calculate_string(string)
        if err_code != 0:
            history.append("\033[31m" + ERROR_CODES[err_code] + "\033[0m")
            continue

        history.append("\033[33m" + string + "\033[0m")


if __name__ == "__main__":
    main()

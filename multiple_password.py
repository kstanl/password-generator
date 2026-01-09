import secrets
import string
import random


min_length = 8
max_length = 20


def generate_password(length, character_sets):
    if not character_sets:
        raise ValueError("At least one character set must be selected.")

    # Guarantee at least one character from each selected set
    password_chars = [secrets.choice(item) for item in character_sets]

    all_characters = "".join(character_sets)
    remaining_length = length - len(password_chars)

    password_chars += [secrets.choice(all_characters) for _ in range(remaining_length)]

    random.shuffle(password_chars)
    return "".join(password_chars)


# PASSWORD LENGTH
while True:
    try:
        password_length = int(input("Enter password length: ").strip())
        if min_length <= password_length <= max_length:
            break
        print(f"Password length must be between {min_length} and {max_length}.")
    except ValueError:
        print("Please enter a valid integer.")


# CHARACTER SETS
character_sets = []

if input("Include uppercase letters? (y/n): ").strip().lower() == "y":
    character_sets.append(string.ascii_uppercase)

if input("Include lowercase letters? (y/n): ").strip().lower() == "y":
    character_sets.append(string.ascii_lowercase)

if input("Include digits? (y/n): ").strip().lower() == "y":
    character_sets.append(string.digits)

if input("Include symbols? (y/n): ").strip().lower() == "y":
    character_sets.append(string.punctuation)

if not character_sets:
    raise ValueError("At least one character type must be selected.")


#  NUMBER OF PASSWORDS
while True:
    try:
        count = int(input("How many passwords do you want to generate? ").strip())
        if count > 0:
            break
        print("Enter a number greater than zero.")
    except ValueError:
        print("Please enter a valid integer.")


# GENERATE PASSWORDS
for i in range(count):
    password = generate_password(password_length, character_sets)
    print(f"Password {i + 1}: {password}")

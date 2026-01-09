# Python Password Generator

A command-line tool for generating secure, random passwords with customizable length and character sets. Built with Python’s secrets module for cryptographic-grade randomness.

# Overview

This project generates strong, random passwords based on user preferences for:

Password length (8–20 characters by default)

Character types (uppercase, lowercase, digits, symbols)

Number of passwords to generate

It ensures at least one character from each selected type is included and uses secure randomization. Ideal for learning Python, practicing CLI input, or generating personal passwords.

# Features

Command-line interface for user input

Customizable password length

Include/exclude character types:

Uppercase letters

Lowercase letters

Digits

Symbols

Generate multiple passwords at once

Ensures at least one character from each selected type

Uses secrets for secure randomness

# Limitations

CLI only; no GUI

No password storage or management

Randomization is secure but not audited for enterprise usage

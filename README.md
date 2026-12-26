_This project has been created as part of the 42 curriculum by lpollini and ..._

## Description
In this project a common model (Qwen3-0.6B) is used by the class ModelConstrainer for the production of a JSON fixed-structure, API-usable request from a given human-friendly prompt. The class provides the method evaluatePrompt() which accepts a string and returns a dict ready for json stringification.

## Instructions
ModelConstrainer has only one interesting method, evaluatePrompt(); the rest of the methods are mainly helpers, not required by the user. The main file is currently set to load a function database from "data/input/functions_definition.json" and a set of prompts from "data/input/function_calling_tests.json" which are sequentially evaluated and the result is printed in the terminal.

Since loading the model is quite slow, it is suggested to work in an interactive environment, or in a Jupyter Notebook.

## Resources
Mainly codex for examples on the use of python features ("What changes from [] and () comprehension?", "What is the use of __init__.py?", "How to get last ierator value"). Other than that the subject was sufficient.

## Usage Example

__Prompt__: "Please salute my firend Gjon"

__Result__: ``` {'prompt': 'Please salute my firend Gjon', 'name': 'fn_greet', 'parameters': {'name': 'Gjon'}} ```

----

__Prompt__: "How do I verify if a string is palindrome"

__Result__: ``` {'prompt': 'How do I verify if a string is palindrome', 'name': 'fn_reverse_string', 'parameters': {'s': 'string'}} ```

The lase example is meant to show that the model can find the 'best match' even if the database is incomplete (indeed, the simplest method to check if a string is palindrome is to copare it with its reverse)

## Timing Results
On my Lenovo laptop [Inter CORE i7-1165G7 11th gen; no CUDA :( ] the result of ```time python main.py``` was:

    real    7m20.853s
    user    28m26.078s
    sys     0m11.815s
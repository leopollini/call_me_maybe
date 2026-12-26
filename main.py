from llm_sdk.Small_LLM_Model import Small_LLM_Model
import json
from ModelConstrainer import ModelConstrainer
from sys import argv

model = Small_LLM_Model()

with open('data/input/functions_definition.json') as f:
    cont = ModelConstrainer(model, json.load(f))

if __name__ == "__main__" and len(argv) != 1:
    print(cont.evaluatePrompt(argv[1]))
else:
    with open('data/input/function_calling_tests.json') as f:
        tests = json.load(f)

    res: list[dict[str, str | dict[str, str | int | float | bool]]] = []
    for t in tests:
        try:
            print("Combumbolating", '"'+t['prompt']+'"')
            if 'done' not in t.keys():
                new = cont.evaluatePrompt(t['prompt'], silent=True)
                print(new)
                new["done"] = "True"
                res.append(new)
        except Exception as e:
            print(type(e), 'while combombulating', t['prompt'])

    with open('data/input/function_calling_tests_out.json', 'w') as f:
        f.write(json.dumps(res))

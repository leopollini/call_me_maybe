from collections.abc import Iterable
from heapq import nlargest
import json
from typing import Any


# Looks for the best match.
# Returns all matches, in case multiple are found
# Stops when there is only one match
# If no matches are found, returns the list of best matches before they were
#   discarded
# xample:
# format_find_best_match("heea", ["hello", "helo", "sos", "haha"]) ->
#   {'hello', 'helo'}
def format_find_best_match(needle: str, haystack: Iterable[str]) -> set[str]:
    hay_cp = set([s for s in haystack])
    for i in range(len(needle)):
        hay_cp_t = set(filter(lambda s: s[i] == needle[i], hay_cp))
        if len(hay_cp_t) == 0:
            return set()
        if len(hay_cp_t) == 1:
            return hay_cp_t
        hay_cp = hay_cp_t
    return hay_cp


class ModelConstrainer:
    class FunctionNameGenerationFailed(Exception):
        def __init__(self, *args: object) -> None:
            super().__init__(*args)

    class ArgGenerationFailed(Exception):
        def __init__(self, *args: object) -> None:
            super().__init__(*args)

    class BadJSONDefinitionFile(Exception):
        def __init__(self, *args: object) -> None:
            super().__init__(*args)

    class BadParameterType(Exception):
        def __init__(self, *args: object) -> None:
            super().__init__(*args)

    class BadModel(Exception):
        def __init__(self, *args: object) -> None:
            super().__init__(*args)

    def __encode_str(self, input: str) -> Iterable[int]:
        return [int(t) for t in self.model.encode(input)[0]]

    def __decode(self, input: list[int]) -> list[str]:
        return [self.model.decode([i]) for i in input]

    def __resolve_encoded(self, enc: Iterable[int]) -> enumerate[float]:
        return enumerate(self.model.get_logits_from_input_ids(enc))

    def __get_best(self, out_enc_arr: enumerate[float]) -> int:
        return max([(v, k) for (k, v) in out_enc_arr])[1]

    def __get_best_n(
            self, count: int,
            out_enc_arr: enumerate[float]
            ) -> list[int]:
        return [
            k for (v, k) in nlargest(count, [(v, k) for (k, v) in out_enc_arr])
            ]

    def generate(self, input: str, best_count: int = 1) -> list[str]:
        return self.__decode(
            self.__get_best_n(
                best_count, self.__resolve_encoded(self.__encode_str(input))
                )
            )

    def __get_fn_from_name(
            self,
            name: str) -> dict[str, str | dict[str, str]] | None:
        for o in self.function_database:
            if o['name'] == name:
                return o
        return None

    def __get_sample_response(self) -> str:
        return "{'prompt': 'Give me a sample template response', 'name': " \
            "'name_of_the_called_function_which_MUST_be_in_the_list', " \
            "'parameters': {'param_a': 'value_of_param_a', " \
            "'param_b': 'value_of_param_b'}}"

    def __get_common_prefix_evil(self, ls: list[str]) -> str:
        return (
            [[""]]+[
                a for a in (
                    [
                        s[0:i+1] for s in ls if i < len(s) and s[i] == ls[0][i]
                        ] for i in range(len(ls[0]))
                    ) if len(a) == len(ls)]
                )[-1][0].rstrip('_').rstrip('-').rstrip("'")

    def __parse_number(self, val: str) -> int | float:
        try:
            return int(val)
        except TypeError:
            try:
                return float(val)
            except TypeError:
                raise ModelConstrainer.ArgGenerationFailed(
                    "Model generated an invalid number parameter"
                    )

    def __generate_until_c(self, input: str, charset: set[str]) -> str:
        out = ""
        for i in range(20):
            gen = self.generate(self.input + out)[0]
            if not self.silent:
                print("Generated:", gen)
            out += gen
            if not self.silent:
                print("Currently:", out)
            pos = next((i for (i, c) in enumerate(out) if c in charset), -1)
            if pos != -1:
                return out[0:pos]
        raise ModelConstrainer.ArgGenerationFailed()

    def __parse_bool(self, value: str) -> bool | None:
        match value.strip().lower():
            case "true" | "1" | "yes":
                return True
            case "false" | "0" | "no":
                return False
            case _:
                return None

    def __init__(
            self, model: Any,
            function_database: Iterable[dict[str, str | dict[str, str]]]
            ) -> None:
        self.model = model
        if (
            not hasattr(model, "encode")
            or not hasattr(model, "get_logits_from_input_ids")
        ):
            if hasattr(model, "generate"):
                self.model.get_logits_from_input_ids = self.model.generate
            if hasattr(model, "decode"):
                self.model.get_logits_from_input_ids = self.model.decode
            raise ModelConstrainer.BadModel(
                "The given model does not provide the required methods"
                )
        self.setDatabase(function_database)
        self.database_str = str(json.dumps(function_database))
        self.functions_names = [str(v['name']) for v in self.function_database]
        self.functions_common_prefix = self.__get_common_prefix_evil(
            self.functions_names
            )

    def getFunctionName(self) -> str:
        output = self.functions_common_prefix
        match: set[str] = set()
        for i in range(10):
            gen = self.generate(self.input + output)[0]
            if not self.silent:
                print("Generated:", gen)
            output += gen
            if not self.silent:
                print("Looking for", output, "in", self.functions_names)
            match_t = format_find_best_match(output, self.functions_names)
            if not self.silent:
                print("best match_tes:", match_t, "\n\n")
            if len(match_t) == 1:
                return match_t.pop()                    # found match
            if len(match_t) == 0:
                if i < 3:                               # diverged too fast
                    raise ModelConstrainer.FunctionNameGenerationFailed()
                else:                                   # diverged suddently
                    return match.pop()
            match = match_t
        return match.pop()                              # random match

    def generateArg(self, tipe: type) -> str | bool | float | int:
        match tipe:
            case 'str' | 'string':
                res = self.__generate_until_c(self.input, ['"', '}', ','])
                self.input += res
                return res
            case 'char':
                res = self.generate(self.input)[0]
                self.input += str(res[0])
                return res
            case 'bool':
                res = self.__generate_until_c(self.input, [',', '}', '"', "'"])
                self.input += str(self.__parse_bool(res))
                return res
            case 'float' | 'int' | 'number':
                res = self.__parse_number(self.__generate_until_c(
                    self.input,
                    [',', '}', "'", '"'])
                    )
                self.input += str(res)
                return res
            case _:
                raise ModelConstrainer.BadParameterType()

    def evaluatePrompt(
            self,
            prompt: str,
            silent: bool = False
            ) -> dict[str, str | dict[str, str | int | float | bool]]:
        self.clear()
        self.prompt = prompt
        self.silent = silent
        if not silent:
            print("Evaluating", prompt)
        self.input = self.database_str
        self.input += self.__get_sample_response()
        self.input += '{"prompt": "' + self.prompt + '", "name":"'
        self.fn_name = self.getFunctionName()
        self.function = self.__get_fn_from_name(self.fn_name)

        self.input += self.fn_name + '", "parameters": {'
        if (
            not self.function
            or 'parameters' not in self.function
            or isinstance(self.function['parameters'], str)
        ):
            raise ModelConstrainer.BadJSONDefinitionFile()
        self.params = self.function['parameters']
        if not isinstance(self.params, dict):
            raise ModelConstrainer.BadJSONDefinitionFile(
                "Function parameters are ill-defined"
                )
        self.params_out: dict[str, str | float | int | bool] = {}
        for (i, (arg, t_type)) in enumerate(self.params.items()):
            if not isinstance(t_type, dict):
                raise self.BadJSONDefinitionFile(
                    "Function parameters are ill-defined"
                    )
            if not silent:
                print("Generating argument", arg, "of type", t_type['type'])
            self.input += '"'+arg+'":"'
            val = self.generateArg(t_type['type'])
            self.params_out[arg] = val
            if i < len(self.params) - 1:
                self.input += '",'
            else:
                self.input += '"}'
        self.input += '}'

        return {
            "prompt": self.prompt,
            "name": self.fn_name,
            "parameters": self.params_out
            }
    # def setOutputFormat(self, formatter: dict) -> None:
    #     self.formatter = formatter

    def clear(self, full: bool = False) -> None:
        self.prompt = str()
        self.input = str()
        self.fn_name = str()
        self.params = {}
        self.function = None
        if not full:
            return
        self.function_database: Iterable[dict[str, str | dict[str, str]]] = []
        self.functions_names = []

    def setDatabase(
            self,
            function_database: Iterable[dict[str, str | dict[str, str]]]
            ) -> None:
        self.function_database = function_database

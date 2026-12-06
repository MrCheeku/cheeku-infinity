"""Declarative argparse generator with strict schema validation."""
import argparse

_TYPES = frozenset({"string", "integer", "number", "boolean"})


def validate_spec(spec):
    if not isinstance(spec, dict) or not isinstance(spec.get("arguments"), list):
        raise ValueError("Spec requires an arguments array.")
    for key in ("name", "description"):
        if key in spec and not isinstance(spec[key], str):
            raise ValueError(f"{key} must be a string.")
    if len(spec["arguments"]) > 100:
        raise ValueError("At most 100 CLI arguments are supported.")

    seen = set()
    for arg in spec["arguments"]:
        if not isinstance(arg, dict):
            raise ValueError("Each argument must be an object.")
        name = arg.get("name")
        if (not isinstance(name, str) or not name.startswith("--")
                or not name[2:].replace("-", "").isalnum() or name == "--help"):
            raise ValueError("Use valid long options such as --output; --help is reserved.")
        if name in seen:
            raise ValueError(f"Duplicate option: {name}")
        seen.add(name)
        kind = arg.get("type", "string")
        if not isinstance(kind, str) or kind not in _TYPES:
            raise ValueError(f"Unsupported type for {name}.")
        if "help" in arg and not isinstance(arg["help"], str):
            raise ValueError(f"Help text for {name} must be a string.")
        if "required" in arg and type(arg["required"]) is not bool:
            raise ValueError(f"required for {name} must be boolean.")
        if kind == "boolean" and arg.get("required", False):
            raise ValueError(f"Boolean option {name} cannot be required; use a default.")
        if "choices" in arg:
            choices = arg["choices"]
            if not isinstance(choices, list) or not choices or len(choices) > 1000:
                raise ValueError(f"Invalid choices for {name}.")
            if any(not isinstance(choice, (str, int, float)) or isinstance(choice, bool) for choice in choices):
                raise ValueError(f"Choices for {name} must be scalar strings or numbers.")
        if "default" in arg:
            default = arg["default"]
            if kind == "boolean" and type(default) is not bool:
                raise ValueError(f"Boolean default for {name} must be true or false.")
            if kind == "integer" and (not isinstance(default, int) or isinstance(default, bool)):
                raise ValueError(f"Default for {name} must be an integer.")
            if kind == "number" and (not isinstance(default, (int, float)) or isinstance(default, bool)):
                raise ValueError(f"Default for {name} must be numeric.")
            if kind == "string" and not isinstance(default, str):
                raise ValueError(f"Default for {name} must be a string.")
            if "choices" in arg and default not in arg["choices"]:
                raise ValueError(f"Default for {name} must be one of its choices.")


def build_parser(spec):
    validate_spec(spec)
    parser = argparse.ArgumentParser(
        prog=spec.get("name", "generated-cli"),
        description=spec.get("description"),
    )
    converters = {"string": str, "integer": int, "number": float}
    for arg in spec["arguments"]:
        kind = arg.get("type", "string")
        options = {"help": arg.get("help", "")}
        if kind == "boolean":
            options["action"] = "store_true"
        else:
            options["type"] = converters[kind]
        if "default" in arg:
            options["default"] = arg["default"]
        if arg.get("required") and kind != "boolean":
            options["required"] = True
        if "choices" in arg:
            options["choices"] = arg["choices"]
        parser.add_argument(arg["name"], **options)
    return parser

"""Declarative argparse generator."""
import argparse

def validate_spec(spec):
    if not isinstance(spec, dict) or not isinstance(spec.get("arguments"), list):
        raise ValueError("Spec requires an arguments array.")
    seen = set()
    for arg in spec["arguments"]:
        name = arg.get("name") if isinstance(arg, dict) else None
        if not isinstance(name, str) or not name.startswith("--") or not name[2:].replace("-", "").isalnum():
            raise ValueError("Use long options such as --output.")
        if name in seen:
            raise ValueError(f"Duplicate option: {name}")
        seen.add(name)
        if arg.get("type", "string") not in {"string", "integer", "number", "boolean"}:
            raise ValueError(f"Unsupported type for {name}.")
        if "choices" in arg and (not isinstance(arg["choices"], list) or not arg["choices"]):
            raise ValueError(f"Invalid choices for {name}.")

def build_parser(spec):
    validate_spec(spec)
    parser = argparse.ArgumentParser(prog=spec.get("name", "generated-cli"),
                                     description=spec.get("description"))
    types = {"string": str, "integer": int, "number": float}
    for arg in spec["arguments"]:
        kind = arg.get("type", "string")
        options = {"help": arg.get("help", "")}
        options["action" if kind == "boolean" else "type"] = "store_true" if kind == "boolean" else types[kind]
        if "default" in arg: options["default"] = arg["default"]
        if arg.get("required") and kind != "boolean": options["required"] = True
        if "choices" in arg: options["choices"] = arg["choices"]
        parser.add_argument(arg["name"], **options)
    return parser

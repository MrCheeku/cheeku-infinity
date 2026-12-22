import pytest
from cheeku_infinity.workspaces.commandfoundry import build_parser, validate_spec

def test_parser_generates_typed_required_and_boolean_options():
    parser = build_parser({"name":"demo","arguments":[
        {"name":"--count","type":"integer","required":True},
        {"name":"--verbose","type":"boolean"},
        {"name":"--mode","choices":["safe","fast"],"default":"safe"}]})
    args = parser.parse_args(["--count","4","--verbose"])
    assert (args.count,args.verbose,args.mode) == (4,True,"safe")

def test_spec_rejects_bad_shape_duplicate_name_type_and_choices():
    cases = [{"arguments":"bad"},{"arguments":[{"name":"bad"}]},
             {"arguments":[{"name":"--x"},{"name":"--x"}]},
             {"arguments":[{"name":"--x","type":"object"}]},
             {"arguments":[{"name":"--x","choices":[]}]}]
    for case in cases:
        with pytest.raises(ValueError):
            validate_spec(case)

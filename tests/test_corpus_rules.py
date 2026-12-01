"""Each client can carry its own answering rules without touching the engine
or leaking into another client's assistant."""
import config
import ask


def test_every_corpus_rule_belongs_to_a_registered_corpus():
    for slug in config.CORPUS_RULES:
        assert slug in config.CORPORA, f"rule for unknown corpus '{slug}'"


def test_tesla_has_a_rule_covering_cost_questions():
    rule = config.CORPUS_RULES["tesla-electric"]
    assert "cost" in rule.lower() or "price" in rule.lower()


def test_system_prompt_includes_the_corpus_rule():
    prompt = ask.system_prompt("tesla-electric")
    assert config.CORPUS_RULES["tesla-electric"] in prompt
    assert "ONLY the provided context" in prompt


def test_a_corpus_without_rules_gets_the_plain_prompt():
    assert ask.system_prompt("sample-business") == ask.SYSTEM


def test_one_clients_rules_never_reach_another(): 
    assert config.CORPUS_RULES["tesla-electric"] not in ask.system_prompt("sample-business")


def test_tesla_rule_forbids_printing_file_names_to_customers():
    rule = config.CORPUS_RULES["tesla-electric"].lower()
    assert "file name" in rule or "filename" in rule
    assert "cite" in rule

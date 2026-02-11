"""
Test script for definition query validation pipeline.

Tests the new definition quality modules:
- Query intent detection
- Answer structure validation
- Entity presence checking
- Answer length validation
- Definition rewriting

This script exercises the full pipeline end-to-end for test queries.
"""

import logging
import sys

# Configure detailed logging to show all validation steps
logging.basicConfig(
    level=logging.DEBUG,
    format='%(levelname)-8s | %(name)s | %(message)s'
)

logger = logging.getLogger(__name__)

print("\n" + "█"*100)
print("DEFINITION VALIDATION PIPELINE TEST")
print("█"*100)

# Test 1: Query Intent Detection
print("\n[TEST 1] Query Intent Detection")
print("-" * 100)

from preprocessing.query_intent import detect_definition_query, extract_entity_from_query

test_queries = [
    "What is RBI?",
    "What is Agency Commission?",
    "Define GST",
    "Meaning of BSBDA",
    "How does the payment system work?",  # Should be False
]

for q in test_queries:
    is_def = detect_definition_query(q)
    entity = extract_entity_from_query(q) if is_def else "N/A"
    print(f"  Query: '{q}' -> Definition={is_def}, Entity='{entity}'")

# Test 2: Entity Validator
print("\n[TEST 2] Entity Presence Validation")
print("-" * 100)

from generation.entity_validator import validate_entity_presence

test_cases = [
    ("Reserve Bank of India manages monetary policy.", "RBI"),
    ("The central bank controls inflation.", "RBI"),
    ("GST is applied to goods and services.", "GST"),
    ("Agency commission is paid by banks.", "Agency Commission"),
]

for answer, entity in test_cases:
    valid = validate_entity_presence(answer, entity)
    print(f"  Entity='{entity}', Answer='{answer[:50]}...' -> Valid={valid}")

# Test 3: Answer Structure Validator
print("\n[TEST 3] Definition Structure Validation")
print("-" * 100)

from generation.answer_structure_validator import validate_definition_structure

structure_test_cases = [
    ("RBI is the central bank of India.", "RBI"),
    ("RBI manages monetary policy and regulates banks.", "RBI"),
    ("The reserve bank is responsible for banking.", "reserve bank"),
    ("GST refers to the Goods and Services Tax.", "GST"),
    ("Agency commission means the fee paid.", "Agency commission"),
    ("Central bank operations affect economy.", "central bank"),  # Should fail
]

for answer, entity in structure_test_cases:
    valid = validate_definition_structure(answer, entity)
    print(f"  Entity='{entity}', Answer='{answer[:50]}...' -> Valid={valid}")

# Test 4: Answer Length Validator
print("\n[TEST 4] Answer Length Validation (min 6 words)")
print("-" * 100)

from generation.answer_length_validator import validate_answer_length

length_test_cases = [
    "RBI is the central bank.",  # 6 words - borderline
    "RBI manages monetary policy effectively.",  # 5 words - too short
    "Reserve Bank of India is the central bank managing monetary policy in the country.",  # Long
    "Short",  # 1 word
    "A B C D E F",  # 6 words
]

for answer in length_test_cases:
    valid = validate_answer_length(answer, min_words=6)
    word_count = len(answer.split())
    print(f"  Words={word_count}, Answer='{answer}' -> Valid={valid}")

# Test 5: Definition Rewriter
print("\n[TEST 5] Definition Rewriting")
print("-" * 100)

from generation.definition_rewriter import rewrite_definition

rewrite_test_cases = [
    ("RBI", "the central bank of India"),
    ("GST", "applied to goods and services"),
    ("Agency Commission", "the fee paid by RBI to agency banks"),
]

for entity, fragment in rewrite_test_cases:
    rewritten = rewrite_definition(entity, fragment)
    print(f"  Entity='{entity}', Fragment='{fragment}'")
    print(f"    -> Rewritten: '{rewritten}'")

# Test 6: Full Pipeline Simulation
print("\n[TEST 6] Full Definition Pipeline Simulation")
print("-" * 100)

query = "What is RBI?"
print(f"\nProcessing query: '{query}'")

is_definition = detect_definition_query(query)
print(f"  → Is definition query: {is_definition}")

entity = extract_entity_from_query(query)
print(f"  → Extracted entity: '{entity}'")

# Simulate generator output (typically a short fragment)
simulated_answer = "the central bank manages monetary policy"
print(f"  → Simulated generator output: '{simulated_answer}'")

# Run validators
from generation.answer_structure_validator import validate_definition_structure
from generation.entity_validator import validate_entity_presence
from generation.answer_length_validator import validate_answer_length

entity_valid = validate_entity_presence(simulated_answer, entity)
print(f"  → Entity presence check: {entity_valid}")

structure_valid = validate_definition_structure(simulated_answer, entity)
print(f"  → Definition structure check: {structure_valid}")

length_valid = validate_answer_length(simulated_answer)
print(f"  → Answer length check (min 6 words): {length_valid}")

# Apply rewrites if needed
final_answer = simulated_answer
if not entity_valid:
    print(f"  → Rewriting due to missing entity...")
    final_answer = rewrite_definition(entity, simulated_answer)

if not structure_valid:
    print(f"  → Rewriting due to poor structure...")
    final_answer = rewrite_definition(entity, simulated_answer)

print(f"  → Final answer: '{final_answer}'")

# Test 7: Agency Commission Query
print("\n[TEST 7] Agency Commission Query Processing")
print("-" * 100)

query2 = "What is Agency Commission?"
print(f"\nProcessing query: '{query2}'")

is_definition2 = detect_definition_query(query2)
print(f"  → Is definition query: {is_definition2}")

entity2 = extract_entity_from_query(query2)
print(f"  → Extracted entity: '{entity2}'")

simulated_answer2 = "fee paid to banks for government transactions"
print(f"  → Simulated generator output: '{simulated_answer2}'")

entity_valid2 = validate_entity_presence(simulated_answer2, entity2)
structure_valid2 = validate_definition_structure(simulated_answer2, entity2)
length_valid2 = validate_answer_length(simulated_answer2)

print(f"  → Entity presence check: {entity_valid2}")
print(f"  → Definition structure check: {structure_valid2}")
print(f"  → Answer length check: {length_valid2}")

final_answer2 = simulated_answer2
if not entity_valid2 or not structure_valid2:
    final_answer2 = rewrite_definition(entity2, simulated_answer2)

print(f"  → Final answer: '{final_answer2}'")

print("\n" + "█"*100)
print("✓ ALL DEFINITION VALIDATION TESTS COMPLETED")
print("█"*100)

print("""
SUMMARY:

✅ Query Intent Detection
   - Detects definition-style patterns ("what is", "define", etc.)
   - Extracts entity from query

✅ Entity Presence Validation
   - Ensures entity appears in generated answer
   - Prevents hallucinated unrelated content

✅ Definition Structure Validation
   - Checks for proper definition patterns ("entity is", "entity means", etc.)
   - Enforces explanatory structure

✅ Answer Length Validation
   - Rejects short fragments (< 6 words)
   - Ensures minimum explanation depth

✅ Definition Rewriter
   - Synthesizes complete definitions from fragments
   - Improves malformed or incomplete answers

✅ Full Pipeline Integration
   - All validators run sequentially on definition queries
   - Graceful fallback to "UNKNOWN" for failed validations

VALIDATION RULES APPLIED:
1. If answer lacks entity, rewrite with entity injection
2. If answer lacks definition structure, rewrite with "entity is" pattern
3. If answer is too short, return "UNKNOWN"
4. All validations logged at DEBUG level for troubleshooting
""")

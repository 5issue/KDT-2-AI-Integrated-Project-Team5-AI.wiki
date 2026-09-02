#!/usr/bin/env python3
"""Build a lossless-structure parser dataset for MFDS COOKRCP01 recipes.

This script intentionally has no Food Master dependency.  It extracts recipe
structure only: sections, ingredient-like spans, quantity syntax, alternatives,
and explicit parse holds.  The raw API field remains the source of truth.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "inbox" / "cookrcp01_all.json"
OUTPUT_DIR = ROOT / "data" / "recipe"
COMPONENTS_CSV = OUTPUT_DIR / "cookrcp01_recipe_component_v1.csv"
OPTIONS_CSV = OUTPUT_DIR / "cookrcp01_recipe_alternative_option_v1.csv"
GOLDSET_CSV = OUTPUT_DIR / "cookrcp01_recipe_parser_goldset_v1_50.csv"
MANIFEST_JSON = OUTPUT_DIR / "cookrcp01_recipe_parser_v1.manifest.json"
GOLDSET_MD = ROOT / "docs" / "research" / "2026-08-31-cookrcp01-recipe-parser-goldset-v1-50.md"

PARSER_VERSION = "cookrcp01_recipe_parser_v1"
SAMPLE_SEED = "cookrcp01-recipe-parser-goldset-v1-50"

SECTION_TERMS = (
    "주재료",
    "부재료",
    "양념장",
    "양념",
    "드레싱",
    "소스소개",
    "고명",
    "토핑",
    "곁들임",
    "채소준비",
    "가정 간편식 재료",
    "추가 재료",
    "반죽",
    "반죽 재료",
    "육수",
    "육수 재료",
)
PREFIX_SECTION_TERMS = (
    "재료",
    "주재료",
    "부재료",
    "양념장",
    "양념",
    "소스소개",
    "소스",
    "고명",
    "토핑",
    "곁들임",
    "채소준비",
    "반죽",
    "반죽 재료",
    "육수 재료",
    "육수",
)
PRIMARY_FORMAT_QUOTAS = {
    "SOURCE_MISSING": 3,
    "HTML_BREAK": 5,
    "BULLET_SECTION": 5,
    "BRACKET_SECTION": 6,
    "COLON_SECTION": 6,
    "BARE_AMOUNT": 5,
    "ALTERNATIVE_OR_MULTI": 3,
    "APPROXIMATE_AMOUNT": 4,
    "PARENTHESIZED_MEASURE": 7,
    "PLAIN": 6,
}

MEASURE_UNIT = (
    r"kg|mg|g|mL|ml|㎖|L|ℓ|개|장|쪽|알|마리|모|봉지|큰\s*술|작은\s*술|"
    r"컵|줌|대|줄기|토막|꼬집|스푼|티스푼|팩|캔|공기|뿌리|단|cm|mm|Ts|ts|T|t|술"
)
NUMBER = r"(?:\d+(?:[.]\d+)?(?:\s*[~\-–]\s*\d+(?:[.]\d+)?)?|\d+\s*/\s*\d+|\d*[¼½¾⅓⅔⅛⅜⅝⅞])"
MEASURE_RE = re.compile(rf"(?P<number>{NUMBER})\s*(?P<unit>{MEASURE_UNIT})", re.IGNORECASE)
BARE_NUMBER_RE = re.compile(rf"(?<!\S)(?P<number>{NUMBER})(?=\s|$|\()")
APPROX_RE = re.compile(r"(?:약간|적당량|소량|조금|기호에\s*따라)")
LEADING_QUANTITY_RE = re.compile(
    rf"^\s*\(?\s*(?:{NUMBER}\s*(?:{MEASURE_UNIT})?|{APPROX_RE.pattern})"
)
SERVING_PREFIX_RE = re.compile(r"^\s*(?:\[\s*)?(?P<serving>\d+\s*인분)(?:\s*\])?(?P<rest>.*)$")
HTML_BREAK_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
HTML_TAG_RE = re.compile(r"</?[^>]+>", re.IGNORECASE)
ARROW_SECTION_RE = re.compile(r"(?:\s>\s+|>\s*\[)")
PAREN_SECTION_RE = re.compile(
    r"^\s*\((?P<label>[^)\n]{0,60}(?:재료|토핑|반죽|필링|크림|머랭|양념)[^)]*)\)\s*(?P<rest>.*)$"
)


COMPONENT_FIELDS = [
    "recipe_id",
    "recipe_name",
    "recipe_category",
    "cooking_method",
    "source_ingredient_text",
    "source_normalization_actions",
    "component_no",
    "component_id",
    "parent_component_id",
    "component_type",
    "section_label_raw",
    "component_text_after_structural_normalization",
    "ingredient_surface_raw",
    "quantity_raw",
    "quantity_value_raw",
    "quantity_unit_raw",
    "household_measure_raw",
    "qualifier_raw",
    "quantity_parse_status",
    "parse_status",
    "parse_hold_reason",
    "parser_version",
]
OPTION_FIELDS = [
    "recipe_id",
    "alternative_group_component_id",
    "option_no",
    "option_id",
    "option_surface_raw",
    "option_parse_status",
    "parser_version",
]
GOLDSET_EXTRA_FIELDS = [
    "review_case_no",
    "primary_format_type",
    "expected_component_type",
    "expected_section_label_raw",
    "expected_ingredient_surface_raw",
    "expected_quantity_raw",
    "expected_quantity_value_raw",
    "expected_quantity_unit_raw",
    "expected_household_measure_raw",
    "expected_quantity_parse_status",
    "expected_parse_status",
    "expected_parse_hold_reason",
    "expected_alternative_options",
    "reviewer",
    "review_note",
]


def compact(value: Any) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]", "", str(value or "")).lower()


def stable_hash(value: str) -> str:
    return hashlib.sha256(f"{SAMPLE_SEED}:{value}".encode()).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def has_bare_amount(text: str) -> bool:
    return bool(re.search(r"[가-힣]\s+\d+(?:[.]\d+)?(?:[,;\n]|$)", text))


def primary_format(text: str) -> str:
    """Assign exactly one review-sample stratum, in risk-first order."""

    if not text.strip():
        return "SOURCE_MISSING"
    # Substitutions and plus-sign composite expressions need their own review
    # cases even when the same source also uses brackets or HTML line breaks.
    if re.search(r"\+| 또는 ", text):
        return "ALTERNATIVE_OR_MULTI"
    if HTML_BREAK_RE.search(text):
        return "HTML_BREAK"
    if re.search(r"[●•]", text):
        return "BULLET_SECTION"
    if "[" in text or "]" in text:
        return "BRACKET_SECTION"
    if re.search(r"(?:양념|소스|드레싱|육수|고명|주재료|부재료|토핑|반죽|곁들임)[^\n]{0,30}[:：]", text):
        return "COLON_SECTION"
    if has_bare_amount(text):
        return "BARE_AMOUNT"
    if APPROX_RE.search(text):
        return "APPROXIMATE_AMOUNT"
    if re.search(r"\([^)]*(?:\d|¼|½|¾|⅓|⅔)[^)]*\)", text):
        return "PARENTHESIZED_MEASURE"
    return "PLAIN"


def source_normalization_actions(text: str) -> str:
    actions: list[str] = []
    if "\r" in text:
        actions.append("CRLF_TO_LF")
    if HTML_BREAK_RE.search(text):
        actions.append("HTML_BREAK_TO_NEWLINE")
    if HTML_TAG_RE.search(text):
        actions.append("HTML_TAG_REMOVED_FOR_STRUCTURE")
    if "[" in text or "]" in text:
        actions.append("BRACKET_SECTION_BOUNDARY")
    if re.search(r"[●•]", text):
        actions.append("BULLET_BOUNDARY")
    # Strip markup before looking for literal ``>`` section arrows; otherwise
    # an HTML closing tag immediately followed by ``[section]`` is a false
    # positive (for example ``</strong>[드레싱]``).
    if ARROW_SECTION_RE.search(HTML_TAG_RE.sub("", text)):
        actions.append("ARROW_SECTION_BOUNDARY")
    return "|".join(actions)


def prepare_for_structural_split(text: str) -> str:
    """Normalize only structural delimiters; never normalize ingredient words."""

    prepared = text.replace("\r\n", "\n").replace("\r", "\n")
    prepared = HTML_BREAK_RE.sub("\n", prepared)
    # Markup is source evidence, not ingredient text.  Keep it in the raw
    # source column, but remove tags before structural splitting.
    prepared = HTML_TAG_RE.sub("", prepared)
    # A short bracket expression is a section label, except an initial serving
    # expression such as [1인분].  Long bracket content remains plain text and
    # is deliberately handled as a hold if it cannot be parsed safely.
    prepared = re.sub(
        r"\[(?!\s*\d+\s*인분\s*\])(?P<label>[^\]\n]{1,60})\]",
        lambda match: f"\n§SECTION§{match.group('label').strip()}\n",
        prepared,
    )
    prepared = prepared.replace("[", "\n").replace("]", "\n")
    prepared = re.sub(r"[●•]", "\n§BULLET§", prepared)
    prepared = re.sub(r"\s+>(?=\s*(?:\n|$))", "", prepared)
    # Recipe sources use ``section > ingredient`` for a section boundary.  A
    # trailing arrow before another marker (``샐러리 20g >[소스소개]``) is also
    # handled: the quantity-bearing left span is not emitted as a section.
    prepared = re.sub(
        r"(?P<header>[^,;\n>]{1,60}?)\s*>\s*(?P<rest>[^,;\n]+)",
        r"\n§SECTION§\g<header>\n\g<rest>",
        prepared,
    )
    # Missing comma before a named section: "소금 0.3g 겨자초장:...".
    prepared = re.sub(
        rf"(?P<measure>{MEASURE_UNIT}|{NUMBER})\s+(?P<header>[*가-힣][*가-힣 ]{{1,24}}):",
        r"\g<measure>\n\g<header>:",
        prepared,
        flags=re.IGNORECASE,
    )
    return prepared


def split_outside_parentheses(text: str) -> list[str]:
    spans: list[str] = []
    buffer: list[str] = []
    depth = 0

    def flush() -> None:
        value = "".join(buffer).strip()
        if value:
            spans.append(value)
        buffer.clear()

    for char in text:
        if char == "(":
            depth += 1
        elif char == ")" and depth:
            depth -= 1
        if depth == 0 and char in {",", ";", "\n"}:
            flush()
        else:
            buffer.append(char)
    flush()
    return spans


def has_quantity_syntax(text: str) -> bool:
    return bool(MEASURE_RE.search(text) or BARE_NUMBER_RE.search(text) or APPROX_RE.search(text))


def clean_label(value: str) -> str:
    return re.sub(r"^[\s·ㆍ:：\-*]+|[\s·ㆍ:：\-*]+$", "", value).strip()


def split_leading_section_prefix(value: str) -> tuple[str, str] | None:
    """Split only explicit section labels; ambiguous ingredient terms stay intact."""

    for term in sorted(PREFIX_SECTION_TERMS, key=len, reverse=True):
        match = re.match(rf"^{re.escape(term)}\s+(?P<rest>.+)$", value)
        if match:
            rest = match.group("rest").strip()
            # ``육수 120g`` is a literal ingredient span, while ``육수 다시마``
            # and ``육수 재료 물`` are source section prefixes.  Only the
            # former starts with a quantity, so protect that case explicitly.
            if term == "육수" and LEADING_QUANTITY_RE.match(rest):
                continue
            return term, rest
    return None


def split_section_prefix(value: str) -> tuple[str, str] | None:
    if ":" not in value and "：" not in value:
        return None
    marker = ":" if ":" in value else "："
    prefix, suffix = value.split(marker, 1)
    prefix = clean_label(prefix)
    if prefix and not has_quantity_syntax(prefix) and len(prefix) <= 80:
        return prefix, suffix.strip()
    return None


def looks_like_recipe_label(value: str, recipe_name: str) -> bool:
    if has_quantity_syntax(value):
        return False
    normalized = compact(value)
    title = compact(recipe_name)
    return bool(normalized and (normalized == title or (len(normalized) >= 4 and normalized in title)))


def parse_quantity(value: str) -> dict[str, str]:
    measures = [candidate for candidate in (MEASURE_RE.search(value), BARE_NUMBER_RE.search(value), APPROX_RE.search(value)) if candidate]
    if not measures:
        return {
            "ingredient_surface_raw": clean_label(value),
            "quantity_raw": "",
            "quantity_value_raw": "",
            "quantity_unit_raw": "",
            "household_measure_raw": "",
            "qualifier_raw": "",
            "quantity_parse_status": "ABSENT",
        }
    chosen = min(measures, key=lambda candidate: candidate.start())
    name_end = chosen.start()
    qualifier = ""
    open_parenthesis = value.rfind("(", 0, chosen.start())
    close_parenthesis = value.rfind(")", 0, chosen.start())
    wrapped_measure = open_parenthesis > close_parenthesis
    if wrapped_measure:
        name_end = open_parenthesis
        qualifier = value[open_parenthesis + 1 : chosen.start()].strip(" ,")
    # Keep all literal parentheses in the ingredient surface.  In particular,
    # the first closing parenthesis in ``스파게티면(건면)(5g)`` belongs to the
    # ingredient name, not to the terminal quantity wrapper.
    ingredient_surface = clean_label(value[:name_end])
    quantity_raw = value[chosen.start() :].strip()
    if wrapped_measure and quantity_raw.endswith(")"):
        quantity_raw = quantity_raw[:-1].rstrip()
    household = ""
    parenthetical = re.search(r"\([^)]*\)", quantity_raw)
    if parenthetical:
        household = parenthetical.group(0)

    quantity_value = ""
    quantity_unit = ""
    status = "APPROXIMATE" if chosen.re is APPROX_RE else "UNIT_MISSING"
    if chosen.re is MEASURE_RE:
        raw_number = chosen.group("number").replace(" ", "")
        quantity_value = raw_number
        quantity_unit = re.sub(r"\s+", "", chosen.group("unit"))
        status = "EXPLICIT_UNIT"
    elif chosen.re is BARE_NUMBER_RE:
        quantity_value = chosen.group("number").replace(" ", "")
    return {
        "ingredient_surface_raw": ingredient_surface,
        "quantity_raw": quantity_raw,
        "quantity_value_raw": quantity_value,
        "quantity_unit_raw": quantity_unit,
        "household_measure_raw": household,
        "qualifier_raw": qualifier,
        "quantity_parse_status": status,
    }


def alternative_options(surface: str) -> list[str]:
    parts = re.split(r"\s+또는\s+", surface)
    return [clean_label(part) for part in parts if clean_label(part)]


def component_row(base: dict[str, str], no: int, component_type: str, text: str, section: str, **fields: str) -> dict[str, str]:
    component_id = f"RCP-{base['recipe_id']}-C{no:03d}"
    row = {
        **base,
        "component_no": str(no),
        "component_id": component_id,
        "parent_component_id": "",
        "component_type": component_type,
        "section_label_raw": section,
        "component_text_after_structural_normalization": text,
        "ingredient_surface_raw": "",
        "quantity_raw": "",
        "quantity_value_raw": "",
        "quantity_unit_raw": "",
        "household_measure_raw": "",
        "qualifier_raw": "",
        "quantity_parse_status": "NOT_APPLICABLE",
        "parse_status": "PARSED",
        "parse_hold_reason": "",
        "parser_version": PARSER_VERSION,
    }
    row.update(fields)
    return row


def parse_recipe(recipe: dict[str, Any]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    source_text = str(recipe.get("RCP_PARTS_DTLS") or "")
    base = {
        "recipe_id": str(recipe.get("RCP_SEQ") or ""),
        "recipe_name": str(recipe.get("RCP_NM") or ""),
        "recipe_category": str(recipe.get("RCP_PAT2") or ""),
        "cooking_method": str(recipe.get("RCP_WAY2") or ""),
        "source_ingredient_text": source_text,
        "source_normalization_actions": source_normalization_actions(source_text),
    }
    if not source_text.strip():
        return [
            component_row(
                base,
                1,
                "SOURCE_MISSING",
                "",
                "",
                parse_status="SOURCE_MISSING",
                parse_hold_reason="SOURCE_INGREDIENT_TEXT_MISSING",
            )
        ], []

    components: list[dict[str, str]] = []
    options: list[dict[str, str]] = []
    current_section = ""
    for raw_span in split_outside_parentheses(prepare_for_structural_split(source_text)):
        span = raw_span.strip()
        forced_section = False
        if span.startswith("§SECTION§"):
            forced_section = True
            span = span.removeprefix("§SECTION§").strip()
        if span.startswith("§BULLET§"):
            forced_section = True
            span = span.removeprefix("§BULLET§").strip()
        if not span:
            continue

        # A label on a line by itself is structural evidence for a section.
        # This intentionally differs from treating a prefix such as "육수
        # 120g" as a section: the latter remains an ingredient.
        standalone_label = clean_label(span)
        if standalone_label in SECTION_TERMS:
            current_section = standalone_label
            components.append(component_row(base, len(components) + 1, "SECTION_HEADER", current_section, current_section))
            continue

        parenthetical_section = PAREN_SECTION_RE.match(span)
        if parenthetical_section:
            current_section = clean_label(parenthetical_section.group("label"))
            components.append(component_row(base, len(components) + 1, "SECTION_HEADER", current_section, current_section))
            span = parenthetical_section.group("rest").strip()
            if not span:
                continue

        leading_section = split_leading_section_prefix(span)
        if leading_section is not None:
            current_section, span = leading_section
            components.append(component_row(base, len(components) + 1, "SECTION_HEADER", current_section, current_section))
            if not span:
                continue

        serving = SERVING_PREFIX_RE.match(span)
        if serving:
            serving_text = serving.group("serving")
            rest = serving.group("rest").strip()
            if rest == "기준":
                serving_text += " 기준"
                rest = ""
            components.append(component_row(base, len(components) + 1, "SERVING_META", serving_text, current_section))
            span = rest
            if not span:
                continue

        section = split_section_prefix(span)
        if section is not None:
            label, remainder = section
            current_section = label
            components.append(component_row(base, len(components) + 1, "SECTION_HEADER", label, current_section))
            span = remainder
            if not span:
                continue
        elif forced_section and not has_quantity_syntax(span):
            current_section = clean_label(span)
            components.append(component_row(base, len(components) + 1, "SECTION_HEADER", current_section, current_section))
            continue
        # Do not infer a section merely because its lexical label appears at
        # the start of a span: "육수 120g" is an ingredient, not a section.
        # Structural markers (brackets, bullets, colons, and line breaks) are
        # the only evidence used at this parsing stage.

        if looks_like_recipe_label(span, base["recipe_name"]):
            components.append(component_row(base, len(components) + 1, "RECIPE_LABEL", span, current_section))
            continue

        parsed = parse_quantity(span)
        # A plus sign is a composite expression in the source.  It may be two
        # components ("요거트(2Ts) + 꿀(1Ts)") or two representations of one
        # quantity ("가지(½개+20g)"); deciding which is semantic work, so the
        # structure parser preserves the entire span as a hold.
        formula = "+" in span
        surface = parsed["ingredient_surface_raw"]
        explicit_alternatives = alternative_options(surface)
        if len(explicit_alternatives) > 1:
            row = component_row(
                base,
                len(components) + 1,
                "ALTERNATIVE_GROUP",
                span,
                current_section,
                **parsed,
                parse_status="PARSED",
            )
            components.append(row)
            for option_no, option_surface in enumerate(explicit_alternatives, 1):
                options.append(
                    {
                        "recipe_id": base["recipe_id"],
                        "alternative_group_component_id": row["component_id"],
                        "option_no": str(option_no),
                        "option_id": f"{row['component_id']}-O{option_no:02d}",
                        "option_surface_raw": option_surface,
                        "option_parse_status": "PARSED",
                        "parser_version": PARSER_VERSION,
                    }
                )
            continue
        if formula:
            components.append(
                component_row(
                    base,
                    len(components) + 1,
                    "COMPOSITE_FORMULA_HOLD",
                    span,
                    current_section,
                    **parsed,
                    parse_status="HOLD",
                    parse_hold_reason="PLUS_COMPOSITE_EXPRESSION_UNRESOLVED",
                )
            )
            continue
        if not surface:
            components.append(
                component_row(
                    base,
                    len(components) + 1,
                    "PARSE_HOLD",
                    span,
                    current_section,
                    parse_status="HOLD",
                    parse_hold_reason="EMPTY_INGREDIENT_SURFACE",
                )
            )
            continue
        components.append(
            component_row(
                base,
                len(components) + 1,
                "INGREDIENT",
                span,
                current_section,
                **parsed,
            )
        )
    if not components:
        components.append(
            component_row(
                base,
                1,
                "PARSE_HOLD",
                "",
                "",
                parse_status="HOLD",
                parse_hold_reason="NO_COMPONENT_EMITTED",
            )
        )
    return components, options


def balanced_pick(recipes: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    by_context: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for recipe in recipes:
        by_context[((recipe.get("RCP_PAT2") or "").strip(), (recipe.get("RCP_WAY2") or "").strip())].append(recipe)
    for bucket in by_context.values():
        bucket.sort(key=lambda recipe: stable_hash(str(recipe.get("RCP_SEQ"))))
    ordered = sorted(by_context, key=lambda key: stable_hash("|".join(key)))
    picked: list[dict[str, Any]] = []
    while len(picked) < count:
        progressed = False
        for key in ordered:
            if by_context[key] and len(picked) < count:
                picked.append(by_context[key].pop(0))
                progressed = True
        if not progressed:
            break
    if len(picked) != count:
        raise ValueError(f"cannot fill stratum: expected {count}, got {len(picked)}")
    return picked


def select_goldset_recipes(recipes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    for format_name, quota in PRIMARY_FORMAT_QUOTAS.items():
        pool = [recipe for recipe in recipes if primary_format(str(recipe.get("RCP_PARTS_DTLS") or "")) == format_name]
        # The combined stratum must contain a real substitution, not only
        # plus-sign formulae.  COOKRCP01 currently has one such source row.
        if format_name == "ALTERNATIVE_OR_MULTI":
            explicit_alternative = [recipe for recipe in pool if " 또는 " in str(recipe.get("RCP_PARTS_DTLS") or "")]
            required = balanced_pick(explicit_alternative, 1)
            selected.extend(required)
            required_ids = {str(recipe["RCP_SEQ"]) for recipe in required}
            pool = [recipe for recipe in pool if str(recipe["RCP_SEQ"]) not in required_ids]
            selected.extend(balanced_pick(pool, quota - len(required)))
        else:
            selected.extend(balanced_pick(pool, quota))
    selected.sort(key=lambda recipe: (list(PRIMARY_FORMAT_QUOTAS).index(primary_format(str(recipe.get("RCP_PARTS_DTLS") or ""))), stable_hash(str(recipe["RCP_SEQ"]))))
    if len(selected) != 50 or len({recipe["RCP_SEQ"] for recipe in selected}) != 50:
        raise ValueError("goldset sampling must contain 50 unique recipes")
    return selected


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def md_escape(value: Any) -> str:
    return str(value or "").replace("|", "\\|").replace("\n", " / ")


def write_goldset_markdown(gold_recipes: list[dict[str, Any]], gold_rows: list[dict[str, str]], options: list[dict[str, str]]) -> None:
    rows_by_recipe: dict[str, list[dict[str, str]]] = defaultdict(list)
    options_by_group: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in gold_rows:
        rows_by_recipe[row["recipe_id"]].append(row)
    for option in options:
        options_by_group[option["alternative_group_component_id"]].append(option)
    lines = [
        "# COOKRCP01 레시피 재료 파서 골드셋 v1 · 50건",
        "",
        "> 상태: **사람 검수 전 파싱 후보**  ",
        f"> 파서: `{PARSER_VERSION}`  ",
        "> 범위: Food Master 연결 없이 원문 구조와 수량 표현만 검수한다.",
        "",
        "## 검수 규칙",
        "",
        "- 원문에 없는 재료, 단위, 필수·선택 의미를 만들지 않는다.",
        "- section 제목은 `SECTION_HEADER`, 레시피 제목 반복은 `RECIPE_LABEL`로 둔다.",
        "- `또는`은 `ALTERNATIVE_GROUP`과 선택지로 보존한다.",
        "- `+`가 든 조성식은 의미 분해 없이 `COMPOSITE_FORMULA_HOLD`로 둔다.",
        "- 잘못 분리됐거나 보류가 필요하면 골드 정답 열에 수정값과 사유를 적는다.",
        "",
        "## 파서 출력 계약",
        "",
        "- 각 행은 원문 재료표의 한 구조 구간이다. 원문 전체는 `source_ingredient_text`에 그대로 보존한다.",
        "- `ingredient_surface_raw`·`quantity_raw`·`section_label_raw`는 원문 표면을 옮긴 값이며 Food Concept, alias, 속성 판정값이 아니다.",
        "- `SERVING_META`, `SECTION_HEADER`, `RECIPE_LABEL`도 재료 행과 분리해 보존한다.",
        "- `ALTERNATIVE_GROUP`의 선택지는 별도 option CSV에 보관한다. 선택지 둘을 필수 재료 두 개로 만들지 않는다.",
        "- 모호한 조성식·재료명 없는 수량·원천 결측은 추정하지 않고 `parse_status=HOLD` 또는 `SOURCE_MISSING`과 사유로 남긴다.",
        "",
        "## 이 골드셋의 완료 기준",
        "",
        "- 사람 검수 뒤 구간 경계 precision·recall 각각 0.98 이상, 구간 유형 정확도 0.98 이상이어야 한다.",
        "- 명시 단위 수량의 파싱 정확도는 0.95 이상이어야 하며, 원천 1,156건은 모두 최소 한 행으로 표현되어야 한다.",
        "- 이 Gate를 통과하기 전에는 Food Master 연결이나 Food Concept 평가로 파서 품질을 해석하지 않는다.",
        "",
        "## 표본 형식 분포",
        "",
        "| 원문 주요 형식 | 레시피 수 |",
        "| --- | ---: |",
    ]
    for format_name, quota in PRIMARY_FORMAT_QUOTAS.items():
        lines.append(f"| {format_name} | {quota} |")
    lines.append("")
    for review_no, recipe in enumerate(gold_recipes, 1):
        recipe_id = str(recipe["RCP_SEQ"])
        lines.extend(
            [
                f"## {review_no}. [{recipe_id}] {md_escape(recipe['RCP_NM'])}",
                "",
                f"- 주요 형식: `{primary_format(str(recipe.get('RCP_PARTS_DTLS') or ''))}`",
                f"- 분류·조리법: {md_escape(recipe.get('RCP_PAT2'))} · {md_escape(recipe.get('RCP_WAY2'))}",
                "",
                "원문:",
                "",
                "```text",
                str(recipe.get("RCP_PARTS_DTLS") or "(원천 재료 결측)"),
                "```",
                "",
                "| 유형 | 구간 | 재료 원문 | 수량 원문 | section | 상태·보류 사유 | 골드 정답 |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in rows_by_recipe[recipe_id]:
            options_text = ""
            if row["component_type"] == "ALTERNATIVE_GROUP":
                options_text = " / 선택지=" + ", ".join(
                    option["option_surface_raw"] for option in options_by_group[row["component_id"]]
                )
            status = row["parse_status"]
            if row["parse_hold_reason"]:
                status += f" · {row['parse_hold_reason']}"
            lines.append(
                "| "
                + " | ".join(
                    md_escape(value)
                    for value in (
                        row["component_type"],
                        row["component_text_after_structural_normalization"],
                        row["ingredient_surface_raw"] + options_text,
                        row["quantity_raw"],
                        row["section_label_raw"],
                        status,
                        "",
                    )
                )
                + " |"
            )
        lines.append("")
    GOLDSET_MD.write_text("\n".join(lines), encoding="utf-8")


def run_unit_tests() -> None:
    def recipe(text: str, name: str = "테스트") -> dict[str, str]:
        return {"RCP_SEQ": "TEST", "RCP_NM": name, "RCP_PAT2": "반찬", "RCP_WAY2": "기타", "RCP_PARTS_DTLS": text}

    rows, _ = parse_recipe(recipe("연두부 75g(3/4모), 칵테일새우 20g(5마리)"))
    ingredients = [row for row in rows if row["component_type"] == "INGREDIENT"]
    assert len(ingredients) == 2
    assert ingredients[0]["ingredient_surface_raw"] == "연두부"
    assert ingredients[0]["quantity_value_raw"] == "75"
    assert ingredients[0]["household_measure_raw"] == "(3/4모)"

    rows, _ = parse_recipe(recipe("[양념장]간장 2g"))
    assert [row["component_type"] for row in rows] == ["SECTION_HEADER", "INGREDIENT"]
    assert rows[-1]["section_label_raw"] == "양념장"

    rows, _ = parse_recipe(recipe("2인분 기준<br>• [추가 재료] 양배추(60g)"))
    assert any(row["component_type"] == "SERVING_META" for row in rows)
    assert any(row["component_type"] == "SECTION_HEADER" for row in rows)
    assert any(row["ingredient_surface_raw"] == "양배추" for row in rows)

    rows, options = parse_recipe(recipe("부추 또는 실파 10g"))
    group = next(row for row in rows if row["component_type"] == "ALTERNATIVE_GROUP")
    assert [option["option_surface_raw"] for option in options if option["alternative_group_component_id"] == group["component_id"]] == ["부추", "실파"]

    rows, _ = parse_recipe(recipe("전분물 60g(전분 30g + 물 30ml)"))
    assert rows[-1]["component_type"] == "COMPOSITE_FORMULA_HOLD"

    rows, _ = parse_recipe(recipe("플레인 요거트(2Ts) + 꿀(1Ts)"))
    assert rows[-1]["component_type"] == "COMPOSITE_FORMULA_HOLD"

    rows, _ = parse_recipe(recipe("스파게티면(건면)(5g), 육수 120g"))
    ingredients = [row for row in rows if row["component_type"] == "INGREDIENT"]
    assert ingredients[0]["ingredient_surface_raw"] == "스파게티면(건면)"
    assert ingredients[0]["quantity_raw"] == "5g"
    assert ingredients[1]["ingredient_surface_raw"] == "육수"

    rows, _ = parse_recipe(recipe("반죽 쑥가루(10g), 반죽 재료 물(200g)"))
    assert [row["component_type"] for row in rows] == [
        "SECTION_HEADER",
        "INGREDIENT",
        "SECTION_HEADER",
        "INGREDIENT",
    ]
    assert rows[0]["section_label_raw"] == "반죽"
    assert rows[1]["ingredient_surface_raw"] == "쑥가루"
    assert rows[2]["section_label_raw"] == "반죽 재료"
    assert rows[3]["ingredient_surface_raw"] == "물"

    rows, _ = parse_recipe(recipe("육수 120g, 육수 다시마(5g), 육수 재료 물(200g)"))
    assert rows[0]["ingredient_surface_raw"] == "육수"
    assert rows[1]["component_type"] == "SECTION_HEADER"
    assert rows[1]["section_label_raw"] == "육수"
    assert rows[2]["ingredient_surface_raw"] == "다시마"
    assert rows[3]["component_type"] == "SECTION_HEADER"
    assert rows[3]["section_label_raw"] == "육수 재료"
    assert rows[4]["ingredient_surface_raw"] == "물"

    rows, _ = parse_recipe(recipe("주재료\n양배추 60g"))
    assert [row["component_type"] for row in rows] == ["SECTION_HEADER", "INGREDIENT"]

    rows, _ = parse_recipe(recipe("크림치즈 > 우유 875ml, 식초 20ml"))
    assert rows[0]["component_type"] == "SECTION_HEADER"
    assert rows[0]["section_label_raw"] == "크림치즈"
    assert rows[1]["ingredient_surface_raw"] == "우유"

    rows, _ = parse_recipe(recipe("샐러리 20g >[소스소개] 식초 2g"))
    ingredients = [row for row in rows if row["component_type"] == "INGREDIENT"]
    assert ingredients[0]["ingredient_surface_raw"] == "샐러리"
    assert ingredients[1]["ingredient_surface_raw"] == "식초"

    rows, _ = parse_recipe(recipe("(반죽재료) 쌀가루 120g"))
    assert [row["component_type"] for row in rows] == ["SECTION_HEADER", "INGREDIENT"]
    assert rows[-1]["ingredient_surface_raw"] == "쌀가루"

    rows, _ = parse_recipe(recipe("캔참치 20g<strong>[드레싱]</strong> 올리브오일 2g"))
    assert any(row["section_label_raw"] == "드레싱" for row in rows)
    assert any(row["ingredient_surface_raw"] == "올리브오일" for row in rows)
    actions = source_normalization_actions("캔참치 20g<strong>[드레싱]</strong> 올리브오일 2g")
    assert "HTML_TAG_REMOVED_FOR_STRUCTURE" in actions
    assert "ARROW_SECTION_BOUNDARY" not in actions

    rows, _ = parse_recipe(recipe("", "결측"))
    assert rows[0]["component_type"] == "SOURCE_MISSING"


def validate(recipes: list[dict[str, Any]], components: list[dict[str, str]], options: list[dict[str, str]], gold_recipes: list[dict[str, Any]]) -> None:
    recipe_ids = {str(recipe["RCP_SEQ"]) for recipe in recipes}
    represented = {row["recipe_id"] for row in components}
    if recipe_ids != represented:
        raise ValueError("every source recipe must emit at least one component")
    if len({row["component_id"] for row in components}) != len(components):
        raise ValueError("component IDs must be unique")
    allowed = {
        "SOURCE_MISSING",
        "SERVING_META",
        "SECTION_HEADER",
        "RECIPE_LABEL",
        "INGREDIENT",
        "ALTERNATIVE_GROUP",
        "COMPOSITE_FORMULA_HOLD",
        "PARSE_HOLD",
    }
    if not all(row["component_type"] in allowed for row in components):
        raise ValueError("unknown component type")
    groups = {row["component_id"] for row in components if row["component_type"] == "ALTERNATIVE_GROUP"}
    if {row["alternative_group_component_id"] for row in options} - groups:
        raise ValueError("alternative option has no parent group")
    if len(gold_recipes) != 50:
        raise ValueError("goldset must contain 50 recipes")
    actual_primary = Counter(primary_format(str(recipe.get("RCP_PARTS_DTLS") or "")) for recipe in gold_recipes)
    if actual_primary != Counter(PRIMARY_FORMAT_QUOTAS):
        raise ValueError(f"goldset stratum mismatch: {dict(actual_primary)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-self-test", action="store_true")
    args = parser.parse_args()
    if not args.skip_self_test:
        run_unit_tests()

    payload = json.loads(SOURCE.read_text(encoding="utf-8"))
    recipes = payload.get("row", [])
    if len(recipes) != int(payload.get("total_count", 0)):
        raise ValueError("source row count does not match total_count")
    components: list[dict[str, str]] = []
    options: list[dict[str, str]] = []
    by_recipe_components: dict[str, list[dict[str, str]]] = {}
    by_recipe_options: dict[str, list[dict[str, str]]] = {}
    for recipe in recipes:
        recipe_components, recipe_options = parse_recipe(recipe)
        components.extend(recipe_components)
        options.extend(recipe_options)
        by_recipe_components[str(recipe["RCP_SEQ"])] = recipe_components
        by_recipe_options[str(recipe["RCP_SEQ"])] = recipe_options

    gold_recipes = select_goldset_recipes(recipes)
    gold_rows = [row for recipe in gold_recipes for row in by_recipe_components[str(recipe["RCP_SEQ"])]]
    gold_options = [option for recipe in gold_recipes for option in by_recipe_options[str(recipe["RCP_SEQ"])]]
    validate(recipes, components, options, gold_recipes)

    write_csv(COMPONENTS_CSV, COMPONENT_FIELDS, components)
    write_csv(OPTIONS_CSV, OPTION_FIELDS, options)
    case_no_by_recipe = {str(recipe["RCP_SEQ"]): str(index) for index, recipe in enumerate(gold_recipes, 1)}
    primary_format_by_recipe = {
        str(recipe["RCP_SEQ"]): primary_format(str(recipe.get("RCP_PARTS_DTLS") or ""))
        for recipe in gold_recipes
    }
    goldset_rows = [
        {
            **row,
            **{field: "" for field in GOLDSET_EXTRA_FIELDS},
            "review_case_no": case_no_by_recipe[row["recipe_id"]],
            "primary_format_type": primary_format_by_recipe[row["recipe_id"]],
        }
        for row in gold_rows
    ]
    write_csv(GOLDSET_CSV, COMPONENT_FIELDS + GOLDSET_EXTRA_FIELDS, goldset_rows)
    write_goldset_markdown(gold_recipes, gold_rows, gold_options)

    manifest = {
        "dataset": "cookrcp01_recipe_parser_v1",
        "parser_version": PARSER_VERSION,
        "source": "inbox/cookrcp01_all.json",
        "source_sha256": sha256(SOURCE),
        "source_recipe_count": len(recipes),
        "component_row_count": len(components),
        "alternative_option_row_count": len(options),
        "component_type_counts": dict(sorted(Counter(row["component_type"] for row in components).items())),
        "quantity_parse_status_counts": dict(sorted(Counter(row["quantity_parse_status"] for row in components).items())),
        "parse_status_counts": dict(sorted(Counter(row["parse_status"] for row in components).items())),
        "parse_hold_reason_counts": dict(sorted(Counter(row["parse_hold_reason"] for row in components if row["parse_hold_reason"]).items())),
        "goldset": {
            "recipe_count": len(gold_recipes),
            "component_row_count": len(gold_rows),
            "alternative_option_row_count": len(gold_options),
            "primary_format_quotas": PRIMARY_FORMAT_QUOTAS,
            "sample_seed": SAMPLE_SEED,
            "review_status": "PENDING_HUMAN_REVIEW",
        },
        "acceptance_gate": {
            "component_boundary_precision_min": 0.98,
            "component_boundary_recall_min": 0.98,
            "component_type_accuracy_min": 0.98,
            "explicit_quantity_parse_accuracy_min": 0.95,
            "all_source_recipes_represented": True,
        },
        "food_master_dependency": False,
    }
    MANIFEST_JSON.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Parsed {len(recipes)} recipes into {len(components)} components.")
    print(f"Alternative options: {len(options)}")
    print(f"Goldset: {len(gold_recipes)} recipes, {len(gold_rows)} component rows.")


if __name__ == "__main__":
    main()

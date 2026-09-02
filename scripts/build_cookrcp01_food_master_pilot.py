#!/usr/bin/env python3
"""Build a deterministic 100-recipe COOKRCP01 -> Food Master review pilot."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
RECIPE_SOURCE = ROOT / "inbox" / "cookrcp01_all.json"
FOOD_MASTER = ROOT / "data" / "food-master" / "food_concept_curated_v2.csv"
FOOD_ALIASES = ROOT / "data" / "food-master" / "food_concept_alias_v1.csv"
ATTRIBUTE_DEFINITIONS = ROOT / "data" / "food-master" / "food_attribute_definition_v1.csv"
OUTPUT_DIR = ROOT / "data" / "recipe"
OUTPUT_CSV = OUTPUT_DIR / "cookrcp01_food_master_pilot_100.csv"
OUTPUT_MANIFEST = OUTPUT_DIR / "cookrcp01_food_master_pilot_100.manifest.json"
OUTPUT_REVIEW = ROOT / "docs" / "research" / "2026-08-31-cookrcp01-food-master-pilot-100.md"

RULE_VERSION = "cookrcp01_food_master_pilot_v1"
SAMPLE_SEED = "cookrcp01-food-master-pilot-100-v1"
CATEGORY_ORDER = ["반찬", "일품", "후식", "밥", "국&찌개", "기타"]
CATEGORY_QUOTAS = {"반찬": 50, "일품": 16, "후식": 12, "밥": 10, "국&찌개": 9, "기타": 3}
CORE_SELECTOR_KEYS = {"part", "form", "milling_form", "state", "size"}
SECTION_TERMS = (
    "재료",
    "주재료",
    "부재료",
    "양념",
    "양념장",
    "소스",
    "드레싱",
    "육수",
    "고명",
    "반죽",
    "토핑",
    "곁들임",
    "채소준비",
    "밑간",
    "소스소개",
)
PROCESSED_SUFFIXES = (
    "소스",
    "드레싱",
    "페이스트",
    "케첩",
    "마요네즈",
    "머스터드",
    "시럽",
    "잼",
    "농축액",
    "추출액",
    "원액",
    "치즈",
    "크림",
    "버터",
    "식초",
    "포도주",
    "와인",
    "청",
    "장",
)
DERIVED_FORM_SUFFIXES = (
    "주스",
    "가루",
    "분말",
    "오일",
    "기름",
    "식용유",
    "즙",
    "액",
)
PREPARATION_PATTERNS = (
    (r"잘게\s*다진", "잘게 다진"),
    (r"다진", "다진"),
    (r"채\s*썬", "채 썬"),
    (r"저민", "저민"),
    (r"슬라이스(?:한)?", "슬라이스"),
    (r"으깬", "으깬"),
    (r"데친", "데친"),
    (r"불린", "불린"),
    (r"껍질(?:을)?\s*벗긴", "껍질 벗긴"),
    (r"손질(?:한)?", "손질"),
    (r"콩카세", "콩카세"),
)

MEASURE_UNIT = (
    r"kg|mg|g|mL|ml|㎖|L|ℓ|개|장|쪽|알|마리|모|봉지|큰\s*술|작은\s*술|"
    r"컵|줌|대|줄기|토막|꼬집|스푼|티스푼|팩|캔|공기|뿌리|단|cm|mm|Ts|ts|T|t|술"
)
NUMBER = r"(?:\d+(?:[.]\d+)?(?:\s*[~\-–]\s*\d+(?:[.]\d+)?)?|\d+\s*/\s*\d+|\d*[¼½¾⅓⅔⅛⅜⅝⅞])"
MEASURE_RE = re.compile(rf"(?P<number>{NUMBER})\s*(?P<unit>{MEASURE_UNIT})", re.IGNORECASE)
BARE_NUMBER_RE = re.compile(rf"(?<!\S)(?P<number>{NUMBER})(?=\s|$|\()")
APPROX_RE = re.compile(r"(?:약간|적당량|소량|조금|기호에\s*따라)")
SERVING_PREFIX_RE = re.compile(r"^\s*(?:\[\s*)?(?:\d+\s*)?인분(?:\s*\])?\s*")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def stable_hash(value: str) -> str:
    return hashlib.sha256(f"{SAMPLE_SEED}:{value}".encode()).hexdigest()


def compact(value: Any) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]", "", str(value or "")).lower()


def complexity_score(text: str) -> int:
    score = 0
    score += int("\n" in text)
    score += int(bool(re.search(r"[●·•]|\[[^\]]+\]", text)))
    score += int(bool(re.search(r"양념|소스|드레싱|육수|고명", text)))
    score += int(text.count(":") >= 2)
    score += int(bool(re.search(r" 또는 |/", text)))
    return score


def complexity_band(text: str) -> str:
    score = complexity_score(text)
    if score <= 1:
        return "LOW"
    if score == 2:
        return "MEDIUM"
    return "HIGH"


def balanced_pick(rows: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    buckets: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        key = ((row.get("RCP_WAY2") or "(blank)").strip(), complexity_band(row.get("RCP_PARTS_DTLS") or ""))
        buckets[key].append(row)
    for bucket in buckets.values():
        bucket.sort(key=lambda row: stable_hash(str(row.get("RCP_SEQ"))))

    ordered_keys = sorted(buckets, key=lambda key: stable_hash("|".join(key)))
    selected: list[dict[str, Any]] = []
    while len(selected) < count:
        progressed = False
        for key in ordered_keys:
            if buckets[key] and len(selected) < count:
                selected.append(buckets[key].pop(0))
                progressed = True
        if not progressed:
            break
    if len(selected) != count:
        raise ValueError(f"could not select requested sample: requested={count}, selected={len(selected)}")
    return selected


def select_sample(recipes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    missing = [row for row in recipes if not str(row.get("RCP_PARTS_DTLS") or "").strip()]
    if len(missing) != 3:
        raise ValueError(f"expected 3 source-missing recipes, got {len(missing)}")

    selected = list(missing)
    missing_by_category = Counter((row.get("RCP_PAT2") or "").strip() for row in missing)
    for category in CATEGORY_ORDER:
        required = CATEGORY_QUOTAS[category] - missing_by_category[category]
        pool = [
            row
            for row in recipes
            if (row.get("RCP_PAT2") or "").strip() == category
            and str(row.get("RCP_PARTS_DTLS") or "").strip()
        ]
        selected.extend(balanced_pick(pool, required))

    selected.sort(
        key=lambda row: (
            CATEGORY_ORDER.index((row.get("RCP_PAT2") or "").strip()),
            stable_hash(str(row.get("RCP_SEQ"))),
        )
    )
    if len(selected) != 100:
        raise ValueError(f"pilot sample must contain 100 recipes, got {len(selected)}")
    actual = Counter((row.get("RCP_PAT2") or "").strip() for row in selected)
    if actual != Counter(CATEGORY_QUOTAS):
        raise ValueError(f"category quota mismatch: {dict(actual)}")
    return selected


def split_top_level(text: str) -> list[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    # Square brackets in this source frequently introduce another ingredient
    # section (for example ``[양념장]간장``) or wrap a complete sub-list.  They
    # must not protect commas like measurement parentheses do.
    text = re.sub(r"\[\s*((?:\d+\s*)?인분)\s*\]", r"\1 ", text)
    text = re.sub(r"\[([^\]\n]{1,60})\]", r"\n\1:\n", text)
    text = text.replace("[", "\n").replace("]", "\n")
    # A few rows omit a comma before a new named section, e.g.
    # ``소금 0.3g 겨자초장:겨자가루 1.5g``.
    text = re.sub(
        rf"(?P<unit>{MEASURE_UNIT})\s+(?P<header>[*가-힣][*가-힣 ]{{1,20}}):",
        r"\g<unit>\n\g<header>:",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        rf"(?P<number>{NUMBER})\s+(?P<header>[*가-힣][*가-힣 ]{{1,20}}):",
        r"\g<number>\n\g<header>:",
        text,
    )
    segments: list[str] = []
    buffer: list[str] = []
    round_depth = 0

    def flush() -> None:
        value = "".join(buffer).strip()
        if value:
            segments.append(value)
        buffer.clear()

    for char in text:
        if char == "(":
            round_depth += 1
        elif char == ")" and round_depth:
            round_depth -= 1
        if round_depth == 0 and char in {",", ";", "\n", "●", "•"}:
            flush()
            continue
        buffer.append(char)
    flush()
    return segments


def contains_measure(text: str) -> bool:
    return bool(MEASURE_RE.search(text) or APPROX_RE.search(text))


def clean_header(value: str) -> str:
    return re.sub(r"^[\s·ㆍ:：\-]+|[\s·ㆍ:：\-]+$", "", value).strip()


def split_section_prefix(segment: str) -> tuple[str, str] | None:
    for marker in (":", "："):
        if marker not in segment:
            continue
        prefix, suffix = segment.split(marker, 1)
        prefix = clean_header(prefix)
        if prefix and not contains_measure(prefix) and len(prefix) <= 60:
            return prefix, suffix.strip()
    return None


def looks_like_header(value: str, recipe_title: str) -> bool:
    cleaned = clean_header(value)
    if not cleaned or contains_measure(cleaned):
        return False
    normalized = compact(cleaned)
    title = compact(recipe_title)
    if normalized in {compact(term) for term in SECTION_TERMS}:
        return True
    if any(normalized.endswith(compact(term)) for term in SECTION_TERMS) and len(normalized) <= 20:
        return True
    if normalized == title:
        return True
    if len(normalized) >= 4 and normalized in title:
        return True
    return False


def parse_amount(value: str) -> dict[str, str]:
    match = MEASURE_RE.search(value)
    approx = APPROX_RE.search(value)
    bare_number = BARE_NUMBER_RE.search(value)
    chosen: re.Match[str] | None = None
    available = [candidate for candidate in (match, approx, bare_number) if candidate is not None]
    if available:
        chosen = min(available, key=lambda candidate: candidate.start())

    if chosen is None:
        name = value.strip(" .·ㆍ:-")
        return {
            "parsed_name": name,
            "amount_raw": "",
            "amount_value": "",
            "amount_unit": "",
            "household_measure_raw": "",
            "ingredient_qualifier_raw": "",
            "parse_status": "NO_AMOUNT",
        }

    name_end = chosen.start()
    qualifier = ""
    open_parenthesis = value.rfind("(", 0, chosen.start())
    close_parenthesis = value.rfind(")", 0, chosen.start())
    amount_wrapped = open_parenthesis > close_parenthesis
    if amount_wrapped:
        name_end = open_parenthesis
        qualifier = value[open_parenthesis + 1 : chosen.start()].strip(" ,")
    name = value[:name_end].strip(" .·ㆍ:-()")
    amount_raw = value[chosen.start() :].strip()
    if amount_wrapped and amount_raw.endswith(")"):
        amount_raw = amount_raw[:-1].rstrip()
    household = ""
    parenthetical = re.search(r"\([^)]*\)", amount_raw)
    if parenthetical:
        household = parenthetical.group(0)

    amount_value = ""
    amount_unit = ""
    if chosen.re is MEASURE_RE:
        raw_number = chosen.group("number").replace(" ", "")
        if re.fullmatch(r"\d+(?:[.]\d+)?", raw_number):
            amount_value = raw_number
        amount_unit = re.sub(r"\s+", "", chosen.group("unit"))
    elif chosen.re is BARE_NUMBER_RE:
        raw_number = chosen.group("number").replace(" ", "")
        if re.fullmatch(r"\d+(?:[.]\d+)?", raw_number):
            amount_value = raw_number
    return {
        "parsed_name": name,
        "amount_raw": amount_raw,
        "amount_value": amount_value,
        "amount_unit": amount_unit,
        "household_measure_raw": household,
        "ingredient_qualifier_raw": qualifier,
        "parse_status": "PARSED" if name else "PARSE_UNCERTAIN",
    }


def preparation_terms(name: str) -> list[str]:
    found: list[str] = []
    for pattern, canonical in PREPARATION_PATTERNS:
        if re.search(pattern, name) and canonical not in found:
            found.append(canonical)
    return found


def parse_recipe(recipe: dict[str, Any], sample_no: int) -> list[dict[str, Any]]:
    source = str(recipe.get("RCP_PARTS_DTLS") or "")
    base = {
        "sample_no": sample_no,
        "recipe_id": str(recipe.get("RCP_SEQ") or ""),
        "recipe_name": str(recipe.get("RCP_NM") or ""),
        "recipe_category": str(recipe.get("RCP_PAT2") or ""),
        "cooking_method": str(recipe.get("RCP_WAY2") or ""),
        "complexity_band": complexity_band(source),
        "source_ingredient_text": source,
        "ingredient_role": "UNSPECIFIED",
    }
    if not source.strip():
        return [
            {
                **base,
                "segment_no": 1,
                "segment_type": "SOURCE_MISSING",
                "section_label_raw": "",
                "raw_segment": "",
                "parsed_name": "",
                "amount_raw": "",
                "amount_value": "",
                "amount_unit": "",
                "household_measure_raw": "",
                "ingredient_qualifier_raw": "",
                "preparation_terms": "",
                "parse_status": "SOURCE_MISSING",
            }
        ]

    rows: list[dict[str, Any]] = []
    current_section = ""
    for raw_segment in split_top_level(source):
        raw_segment = raw_segment.strip()
        if re.fullmatch(r"\s*\d+\s*인분\s*기준\s*", raw_segment):
            rows.append(
                {
                    **base,
                    "segment_no": len(rows) + 1,
                    "segment_type": "SECTION_HEADER",
                    "section_label_raw": raw_segment,
                    "raw_segment": raw_segment,
                    "parsed_name": "",
                    "amount_raw": "",
                    "amount_value": "",
                    "amount_unit": "",
                    "household_measure_raw": "",
                    "ingredient_qualifier_raw": "",
                    "preparation_terms": "",
                    "parse_status": "NOT_APPLICABLE",
                }
            )
            continue
        cleaned = SERVING_PREFIX_RE.sub("", raw_segment).strip()
        cleaned = re.sub(r"^[·ㆍ]+\s*", "", cleaned).strip()
        if not cleaned:
            continue

        section_split = split_section_prefix(cleaned)
        if section_split is not None:
            prefix, suffix = section_split
            current_section = prefix
            rows.append(
                {
                    **base,
                    "segment_no": len(rows) + 1,
                    "segment_type": "SECTION_HEADER",
                    "section_label_raw": prefix,
                    "raw_segment": prefix,
                    "parsed_name": "",
                    "amount_raw": "",
                    "amount_value": "",
                    "amount_unit": "",
                    "household_measure_raw": "",
                    "ingredient_qualifier_raw": "",
                    "preparation_terms": "",
                    "parse_status": "NOT_APPLICABLE",
                }
            )
            cleaned = suffix
            if not cleaned:
                continue

        leading_section = re.match(
            rf"^({'|'.join(sorted((re.escape(term) for term in SECTION_TERMS), key=len, reverse=True))})\s+(.+)$",
            cleaned,
        )
        if leading_section:
            current_section = leading_section.group(1)
            rows.append(
                {
                    **base,
                    "segment_no": len(rows) + 1,
                    "segment_type": "SECTION_HEADER",
                    "section_label_raw": current_section,
                    "raw_segment": current_section,
                    "parsed_name": "",
                    "amount_raw": "",
                    "amount_value": "",
                    "amount_unit": "",
                    "household_measure_raw": "",
                    "ingredient_qualifier_raw": "",
                    "preparation_terms": "",
                    "parse_status": "NOT_APPLICABLE",
                }
            )
            cleaned = leading_section.group(2).strip()

        if looks_like_header(cleaned, base["recipe_name"]):
            current_section = clean_header(cleaned)
            rows.append(
                {
                    **base,
                    "segment_no": len(rows) + 1,
                    "segment_type": "SECTION_HEADER",
                    "section_label_raw": current_section,
                    "raw_segment": raw_segment,
                    "parsed_name": "",
                    "amount_raw": "",
                    "amount_value": "",
                    "amount_unit": "",
                    "household_measure_raw": "",
                    "ingredient_qualifier_raw": "",
                    "preparation_terms": "",
                    "parse_status": "NOT_APPLICABLE",
                }
            )
            continue

        parsed = parse_amount(cleaned)
        rows.append(
            {
                **base,
                "segment_no": len(rows) + 1,
                "segment_type": "INGREDIENT",
                "section_label_raw": current_section,
                "raw_segment": raw_segment,
                **parsed,
                "preparation_terms": "|".join(preparation_terms(parsed["parsed_name"])),
            }
        )
    return rows


class RecipeFoodMatcher:
    def __init__(self) -> None:
        concepts = [
            row
            for row in read_csv(FOOD_MASTER)
            if row.get("concept_status") == "APPROVED" or row.get("concept_level") == "LOGICAL_PARENT"
        ]
        aliases = [row for row in read_csv(FOOD_ALIASES) if row.get("alias_status") == "APPROVED"]
        definitions = {row["attribute_key"]: row for row in read_csv(ATTRIBUTE_DEFINITIONS)}
        self.concepts = concepts
        self.concept_by_name = {compact(row["food_concept_name"]): row for row in concepts}
        self.definition_by_key = definitions
        self.terms: list[dict[str, Any]] = []

        for concept in concepts:
            seen: set[str] = set()
            for field in ("food_concept_name", "display_name", "normalized_identity_name"):
                raw_term = str(concept.get(field) or "").strip()
                normalized = compact(raw_term)
                if not normalized or normalized in seen:
                    continue
                seen.add(normalized)
                self.terms.append(
                    {
                        "term": raw_term,
                        "normalized_term": normalized,
                        "method": "canonical_name",
                        "concept": concept,
                        "category_bound": False,
                        "attributes": [],
                    }
                )

        for alias in aliases:
            concept = self.concept_by_name.get(compact(alias.get("food_concept_name")))
            if concept is None:
                continue
            attributes: list[tuple[str, str]] = []
            key = str(alias.get("facet_type") or "").strip()
            value = str(alias.get("facet_value") or "").strip()
            if key in CORE_SELECTOR_KEYS and value:
                attributes.append((key, value))
            self.terms.append(
                {
                    "term": alias["alias"],
                    "normalized_term": compact(alias["alias"]),
                    "method": "approved_alias",
                    "concept": concept,
                    "category_bound": bool(str(alias.get("required_category_term") or "").strip()),
                    "attributes": attributes,
                }
            )

    @staticmethod
    def _term_matches(term: str, text: str) -> bool:
        if len(term) == 1:
            return term == text
        return term in text

    @staticmethod
    def _looks_processed(text: str) -> bool:
        normalized = compact(text)
        return any(normalized.endswith(compact(suffix)) for suffix in PROCESSED_SUFFIXES)

    @staticmethod
    def _looks_derived_form(text: str) -> bool:
        normalized = compact(text)
        return any(normalized.endswith(compact(suffix)) for suffix in DERIVED_FORM_SUFFIXES)

    @staticmethod
    def _looks_multi(text: str) -> bool:
        return bool(re.search(r"(?:[가-힣](?:와|과)\s+[가-힣]|&|\+|\s또는\s)", text))

    def match(self, parsed_row: dict[str, Any]) -> dict[str, Any]:
        segment_type = parsed_row["segment_type"]
        if segment_type == "SOURCE_MISSING":
            return self._empty_result("SOURCE_MISSING", "SOURCE_INGREDIENT_TEXT_MISSING")
        if segment_type != "INGREDIENT":
            return self._empty_result("NOT_APPLICABLE", "SECTION_HEADER_OR_TITLE")

        name = str(parsed_row.get("parsed_name") or "").strip()
        normalized = compact(name)
        if not normalized or parsed_row.get("parse_status") == "PARSE_UNCERTAIN":
            return self._empty_result("UNMAPPED", "PARSE_UNCERTAIN")

        matching_terms = [term for term in self.terms if self._term_matches(term["normalized_term"], normalized)]
        exact_terms = [term for term in matching_terms if term["normalized_term"] == normalized]
        exact_canonical_terms = [term for term in exact_terms if term["method"] == "canonical_name"]
        canonical_suffix_match = any(
            term["method"] == "canonical_name"
            and len(term["normalized_term"]) >= 2
            and normalized.endswith(term["normalized_term"])
            for term in matching_terms
        )
        if self._looks_derived_form(name) and not exact_terms and not canonical_suffix_match:
            return self._empty_result("UNMAPPED", "DERIVED_FORM_OR_ALIAS_REVIEW")
        if self._looks_processed(name) and not exact_terms and not canonical_suffix_match:
            return self._empty_result("UNMAPPED", "PROCESSED_OR_COMPOUND_INGREDIENT")
        if self._looks_multi(str(parsed_row.get("raw_segment") or name)):
            return self._empty_result("UNMAPPED", "MULTI_INGREDIENT_EXPRESSION")
        if not matching_terms:
            if self._looks_derived_form(name):
                reason = "DERIVED_FORM_OR_ALIAS_REVIEW"
            elif self._looks_processed(name):
                reason = "PROCESSED_OR_COMPOUND_INGREDIENT"
            else:
                reason = "NO_FOOD_CONCEPT_CANDIDATE"
            return self._empty_result("UNMAPPED", reason)

        if exact_canonical_terms:
            matching_terms = exact_canonical_terms
        else:
            longest = max(len(term["normalized_term"]) for term in matching_terms)
            matching_terms = [term for term in matching_terms if len(term["normalized_term"]) == longest]
        by_concept: dict[str, dict[str, Any]] = {}
        for term in matching_terms:
            concept_id = str(term["concept"]["food_concept_id"])
            previous = by_concept.get(concept_id)
            if previous is None or (previous["category_bound"] and not term["category_bound"]):
                by_concept[concept_id] = term
            elif previous is not None:
                previous_attrs = set(previous["attributes"])
                previous_attrs.update(term["attributes"])
                previous["attributes"] = sorted(previous_attrs)
        candidates = sorted(by_concept.values(), key=lambda item: int(item["concept"]["food_concept_id"]))

        if len(candidates) > 1:
            return {
                **self._candidate_result(candidates),
                "mapping_status": "AMBIGUOUS",
                "unmapped_reason": "AMBIGUOUS_CONCEPT",
            }

        candidate = candidates[0]
        status = "REVIEW" if candidate["category_bound"] else "MATCHED"
        reason = "ALIAS_SCOPE_REVIEW" if candidate["category_bound"] else ""
        return {
            **self._candidate_result(candidates),
            "mapping_status": status,
            "unmapped_reason": reason,
        }

    def _candidate_result(self, candidates: list[dict[str, Any]]) -> dict[str, Any]:
        concept_ids = []
        concept_names = []
        source_paths = []
        methods = []
        terms = []
        attributes: list[str] = []
        for candidate in candidates:
            concept = candidate["concept"]
            concept_ids.append(str(concept["food_concept_id"]))
            concept_names.append(concept["food_concept_name"])
            large = concept["large_category_name"]
            parent = concept["representative_food_name_raw"]
            middle = concept["middle_category_name"]
            source_paths.append(f"{large} > {parent} > {middle}" if middle else f"{large} > {parent}")
            methods.append(candidate["method"])
            terms.append(candidate["term"])
            attributes.extend(f"{key}={value}" for key, value in candidate["attributes"])

        attribute_keys = {value.split("=", 1)[0] for value in attributes}
        if "part" in attribute_keys:
            requirement_mode = "EXACT_SELECTOR"
        elif attribute_keys:
            requirement_mode = "PREFERRED_SELECTOR"
        else:
            requirement_mode = "CONCEPT_ONLY"
        return {
            "candidate_food_concept_ids": "|".join(concept_ids),
            "candidate_food_concepts": "|".join(concept_names),
            "candidate_source_paths": "|".join(source_paths),
            "match_methods": "|".join(methods),
            "matched_terms": "|".join(terms),
            "candidate_attributes": "|".join(sorted(set(attributes))),
            "requirement_match_mode": requirement_mode,
        }

    @staticmethod
    def _empty_result(status: str, reason: str) -> dict[str, Any]:
        return {
            "candidate_food_concept_ids": "",
            "candidate_food_concepts": "",
            "candidate_source_paths": "",
            "match_methods": "",
            "matched_terms": "",
            "candidate_attributes": "",
            "requirement_match_mode": "NOT_EVALUATED",
            "mapping_status": status,
            "unmapped_reason": reason,
        }


def build_rows(sample: list[dict[str, Any]]) -> list[dict[str, Any]]:
    matcher = RecipeFoodMatcher()
    result: list[dict[str, Any]] = []
    for sample_no, recipe in enumerate(sample, 1):
        for parsed in parse_recipe(recipe, sample_no):
            result.append(
                {
                    **parsed,
                    **matcher.match(parsed),
                    "expected_segment_type": "",
                    "expected_parsed_name": "",
                    "expected_food_concept": "",
                    "expected_attributes": "",
                    "expected_status": "",
                    "expected_unmapped_reason": "",
                    "review_note": "",
                    "mapping_rule_version": RULE_VERSION,
                }
            )
    return result


def write_csv(rows: list[dict[str, Any]]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def md_escape(value: Any) -> str:
    return str(value or "").replace("|", "\\|").replace("\n", " / ")


def display_candidate(row: dict[str, Any]) -> str:
    if row["candidate_food_concepts"]:
        names = row["candidate_food_concepts"].split("|")
        paths = row["candidate_source_paths"].split("|")
        if len(names) > 1 and len(names) == len(paths):
            value = " / ".join(f"{name} ({path})" for name, path in zip(names, paths))
        else:
            value = row["candidate_food_concepts"]
        if row["candidate_attributes"]:
            value += f" + {row['candidate_attributes']}"
        return value
    return "없음"


def write_review(sample: list[dict[str, Any]], rows: list[dict[str, Any]]) -> None:
    by_sample: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_sample[int(row["sample_no"])].append(row)

    ingredient_rows = [row for row in rows if row["segment_type"] == "INGREDIENT"]
    status_counts = Counter(row["mapping_status"] for row in ingredient_rows)
    reason_counts = Counter(row["unmapped_reason"] for row in ingredient_rows if row["unmapped_reason"])
    automatic_rate = status_counts["MATCHED"] / len(ingredient_rows) if ingredient_rows else 0
    lines = [
        "# COOKRCP01 × Food Master 연결 파일럿 100건",
        "",
        "> 상태: **사람 검수 전 기계 후보**  ",
        f"> 규칙: `{RULE_VERSION}`  ",
        "> 목적: 재료 분리 품질과 현재 Food Master의 레시피 커버리지·공백을 점검한다.",
        "",
        "## 읽는 방법",
        "",
        "- `후보`는 확정 정답이 아니다.",
        "- `REVIEW`는 상품 카테고리를 전제로 승인된 alias가 레시피에서도 유효한지 확인해야 한다.",
        "- `준비 표현`은 `다진`, `채 썬`처럼 사용자가 조리할 수 있는 동작이며 상품 필수 selector가 아니다.",
        "- `골드셋 정답`에는 올바른 Food Concept 또는 `없음 + 사유`를 적는다.",
        "- 필수·선택 여부는 원문 근거가 없어 이번 파일럿에서 확정하지 않는다.",
        "",
        "## 레시피 재료 원문은 이렇게 생겼다",
        "",
        "COOKRCP01은 재료가 이미 한 행씩 구조화돼 있지 않다. 하나의 `RCP_PARTS_DTLS` 문자열 안에",
        "재료·수량·가정용 단위·섹션 제목·설명이 함께 들어 있다.",
        "",
        "| 실제 원문 표현 | 의미 | 현재 파싱 결과 |",
        "| --- | --- | --- |",
        "| `연두부 75g(3/4모), 칵테일새우 20g(5마리)` | 쉼표로 분리된 기본 재료 목록 | 두 재료 행. `75g`은 정량, `(3/4모)`는 가정용 보조 단위로 보존 |",
        "| `양념장 : 저염간장 3g, 다진 마늘 2g` | 섹션 제목과 같은 줄의 재료 | `양념장`은 section, 간장·마늘은 재료 행 |",
        "| `[양념장]간장 2g` 또는 `2인분 기준<br>...` | 대괄호 섹션과 HTML 줄바꿈이 섞인 표현 | 대괄호는 section 경계, `<br>`은 줄바꿈으로 바꾼 뒤 분리 |",
        "| `돼지고기(불고기용, 100g)` | 수량 괄호 안에 용도 설명이 포함된 표현 | 재료=`돼지고기`, 수량=`100g`, 한정 표현=`불고기용` |",
        "| `된장 2, 대파 10` | 단위 없는 수량 | 재료와 숫자는 분리하되 단위는 비워 둠; `g`로 추정하지 않음 |",
        "| `플레인 요거트(2Ts) + 꿀(1Ts)` | 하나의 구간에 두 재료가 합쳐진 표현 | 단일 재료로 억지 확정하지 않고 `MULTI_INGREDIENT_EXPRESSION`으로 검수 |",
        "",
        "원문 전체는 CSV의 `source_ingredient_text`에 그대로 보존한다. 아래 파싱 결과는 원문을 대체하지 않는",
        "검수용 파생값이다.",
        "",
        "## 현재 파싱 방식",
        "",
        "1. `<br>`는 줄바꿈으로, 대괄호 section은 section 경계로만 정규화한다.",
        "2. 괄호 내부를 보호한 상태에서 쉼표·세미콜론·줄바꿈·글머리표로 구간을 나눈다.",
        "3. `양념장`, `소스`, `육수`, `고명` 등 제목은 재료가 아닌 `SECTION_HEADER`로 보존한다.",
        "4. 각 재료 구간에서 재료명, 수량, 단위, 괄호 안 가정용 단위, 준비·한정 표현을 분리한다.",
        "5. 현재 Food Concept 정본명과 승인 alias만 대조한다. 상품 카테고리가 필요한 alias는 자동 확정하지 않는다.",
        "6. `다진`, `채 썬` 등은 조리 준비 표현으로 보존할 뿐, 상품이 이미 손질돼 있어야 한다고 판단하지 않는다.",
        "",
        "## 기계 후보 요약",
        "",
        f"- 표본 레시피: {len(sample)}건",
        f"- 파싱된 재료 행: {len(ingredient_rows)}건",
        f"- 상태: {', '.join(f'{key} {value}' for key, value in sorted(status_counts.items()))}",
        f"- 자동 연결 후보율: {automatic_rate:.1%} (정확도가 아니라 검수 전 후보 비율)",
        "- 원천 재료 결측 레시피: 3건",
        "",
        "## 사유별 검토 목록",
        "",
        "아래 사유는 정답 판정이 아니라, 사람이 어떤 종류의 결정을 내려야 하는지를 먼저 나누기 위한 기계 분류다.",
        "",
    ]

    reason_descriptions = (
        ("AMBIGUOUS_CONCEPT", "같은 재료 표현이 현재 Food Master의 복수 branch와 연결된다.", 30),
        ("ALIAS_SCOPE_REVIEW", "상품 카테고리 근거가 있어야 안전한 기존 alias가 레시피에 등장했다.", 30),
        ("NO_FOOD_CONCEPT_CANDIDATE", "현재 Concept명·승인 alias 어느 쪽에도 후보가 없다.", 40),
        ("DERIVED_FORM_OR_ALIAS_REVIEW", "가루·즙·오일처럼 형태 alias 또는 별도 조리재료 Concept일 수 있다.", 40),
        ("PROCESSED_OR_COMPOUND_INGREDIENT", "소스·장·크림 등 복합·가공 재료여서 원물 Concept으로 축약하면 위험하다.", 40),
        ("MULTI_INGREDIENT_EXPRESSION", "한 구간에 둘 이상의 재료가 결합돼 있어 먼저 분리 규칙 검수가 필요하다.", 20),
    )
    for reason, description, limit in reason_descriptions:
        grouped: dict[tuple[str, str, str], int] = Counter(
            (
                row["parsed_name"],
                display_candidate(row),
            )
            for row in ingredient_rows
            if row["unmapped_reason"] == reason
        )
        lines.extend(
            [
                f"### {reason} · {reason_counts[reason]}행",
                "",
                description,
                "",
                "| 재료 표현 | 빈도 | 기계 후보 |",
                "| --- | ---: | --- |",
            ]
        )
        for (name, candidate), count in sorted(
            grouped.items(), key=lambda item: (-item[1], compact(item[0][0]))
        )[:limit]:
            lines.append(
                f"| {md_escape(name)} | {count} | {md_escape(candidate)} |"
            )
        lines.append("")

    for recipe in sample:
        sample_no = next(int(row["sample_no"]) for row in rows if row["recipe_id"] == str(recipe["RCP_SEQ"]))
        lines.extend(
            [
                f"## {sample_no}. [{md_escape(recipe['RCP_SEQ'])}] {md_escape(recipe['RCP_NM'])}",
                "",
                f"- 분류: {md_escape(recipe.get('RCP_PAT2'))}",
                f"- 조리 방법: {md_escape(recipe.get('RCP_WAY2'))}",
                f"- 파싱 복잡도: {complexity_band(recipe.get('RCP_PARTS_DTLS') or '')}",
                "",
                "| 구간 | 원문 | 파싱 재료 | 양·단위 | 준비·한정 표현 | 후보 | 상태·사유 | 골드셋 정답 |",
                "| --- | --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in by_sample[sample_no]:
            amount = row["amount_raw"] or "-"
            preparation_values = [
                value for value in (row["preparation_terms"], row["ingredient_qualifier_raw"]) if value
            ]
            preparation = " / ".join(preparation_values) or "-"
            status_reason = row["mapping_status"]
            if row["unmapped_reason"]:
                status_reason += f" · {row['unmapped_reason']}"
            lines.append(
                "| "
                + " | ".join(
                    md_escape(value)
                    for value in (
                        row["section_label_raw"] or row["segment_type"],
                        row["raw_segment"] or "(원천 재료 없음)",
                        row["parsed_name"] or "-",
                        amount,
                        preparation,
                        display_candidate(row),
                        status_reason,
                        "",
                    )
                )
                + " |"
            )
        lines.append("")
    OUTPUT_REVIEW.write_text("\n".join(lines), encoding="utf-8")


def write_manifest(sample: list[dict[str, Any]], rows: list[dict[str, Any]]) -> None:
    ingredient_rows = [row for row in rows if row["segment_type"] == "INGREDIENT"]
    manifest = {
        "dataset": "cookrcp01_food_master_pilot_100",
        "rule_version": RULE_VERSION,
        "sample_seed": SAMPLE_SEED,
        "source": "inbox/cookrcp01_all.json",
        "source_sha256": sha256(RECIPE_SOURCE),
        "food_master": "data/food-master/food_concept_curated_v2.csv",
        "food_master_sha256": sha256(FOOD_MASTER),
        "alias_source": "data/food-master/food_concept_alias_v1.csv",
        "alias_source_sha256": sha256(FOOD_ALIASES),
        "source_recipe_count": 1156,
        "sample_recipe_count": len(sample),
        "sample_category_counts": dict(sorted(Counter(row["RCP_PAT2"] for row in sample).items())),
        "sample_cooking_method_counts": dict(sorted(Counter(row["RCP_WAY2"] for row in sample).items())),
        "sample_complexity_counts": dict(
            sorted(Counter(complexity_band(row.get("RCP_PARTS_DTLS") or "") for row in sample).items())
        ),
        "segment_count": len(rows),
        "ingredient_row_count": len(ingredient_rows),
        "segment_type_counts": dict(sorted(Counter(row["segment_type"] for row in rows).items())),
        "mapping_status_counts": dict(sorted(Counter(row["mapping_status"] for row in ingredient_rows).items())),
        "unmapped_reason_counts": dict(
            sorted(Counter(row["unmapped_reason"] for row in ingredient_rows if row["unmapped_reason"]).items())
        ),
        "review_status": "PENDING_HUMAN_REVIEW",
        "acceptance_gate": {
            "ingredient_split_precision_min": 0.95,
            "ingredient_split_recall_min": 0.95,
            "automatic_concept_mapping_precision_min": 0.98,
            "all_rows_require_status_or_reason": True,
        },
    }
    OUTPUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate(sample: list[dict[str, Any]], rows: list[dict[str, Any]]) -> None:
    if len({row["RCP_SEQ"] for row in sample}) != 100:
        raise ValueError("sample recipe IDs are not unique")
    if Counter(row["RCP_PAT2"] for row in sample) != Counter(CATEGORY_QUOTAS):
        raise ValueError("sample category counts changed")
    for row in rows:
        if not row["mapping_status"]:
            raise ValueError(f"row has no mapping status: {row['recipe_id']}:{row['segment_no']}")
        if row["mapping_status"] in {"UNMAPPED", "AMBIGUOUS", "REVIEW", "SOURCE_MISSING", "NOT_APPLICABLE"} and not row["unmapped_reason"]:
            raise ValueError(f"non-matched row has no reason: {row['recipe_id']}:{row['segment_no']}")
        if row["mapping_status"] == "MATCHED" and not row["candidate_food_concept_ids"]:
            raise ValueError(f"matched row has no concept: {row['recipe_id']}:{row['segment_no']}")


def main() -> None:
    payload = json.loads(RECIPE_SOURCE.read_text(encoding="utf-8"))
    recipes = payload.get("row", [])
    if len(recipes) != int(payload.get("total_count", 0)):
        raise ValueError("recipe snapshot row count does not match total_count")
    sample = select_sample(recipes)
    rows = build_rows(sample)
    validate(sample, rows)
    write_csv(rows)
    write_review(sample, rows)
    write_manifest(sample, rows)
    print(f"Built {len(sample)}-recipe pilot with {len(rows)} review rows.")
    print(f"CSV: {OUTPUT_CSV}")
    print(f"Review: {OUTPUT_REVIEW}")
    print(f"Manifest: {OUTPUT_MANIFEST}")


if __name__ == "__main__":
    main()

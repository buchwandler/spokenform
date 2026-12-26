from __future__ import annotations

import re

import pytest

from spokenform import (
    GlossaryEntry,
    PreparationConfig,
    SpeechProfile,
    TokenAnnotation,
    add_abbreviation,
    has_abbreviation,
    prepare,
    prepare_for_kokorog2p,
    prepare_for_piperg2p,
    remove_abbreviation,
    reset_abbreviations,
)

ABBREVIATION_ONLY = PreparationConfig(
    language="en",
    expand_structured=False,
    expand_numbers=False,
    normalize_whitespace=False,
    use_spacy=False,
)

ID_PRONUNCIATION_FIXTURE = (
    "Please show me your ID. Bring your I.D. card. The IDs are valid. "
    "The ID’s owner left. The ID's owner left. The id and ego. "
    "ART is reading the ID. B-E. NASA WORLD ID123."
)
ID_PRONUNCIATION_EXPECTED = (
    "Please show me your I D. Bring your I D card. The I Ds are valid. "
    "The I D’s owner left. The I D's owner left. The id and ego. "
    "ART is reading the I D. B-E NASA WORLD ID123."
)
ID_ANNOTATIONS = tuple(
    TokenAnnotation(match.start(), match.end(), text=match.group(), pos="PROPN")
    for match in re.finditer(
        r"I\.D\.|ID123|ID['’]s|IDs|ID|id|B-E|NASA|WORLD", ID_PRONUNCIATION_FIXTURE
    )
)

EN_ABBREVIATION_CASES = (
    ("Prof. Smith teaches math", "Professor Smith teaches math"),
    ("Dr. Johnson is here", "Doctor Johnson is here"),
    ("Rev. Martin spoke", "Reverend Martin spoke"),
    ("Mr. Anderson called", "Mister Anderson called"),
    ("Mrs. Wilson arrived", "Missus Wilson arrived"),
    ("Ms. Taylor is ready", "Miss Taylor is ready"),
    ("Lt. Davis reported", "Lieutenant Davis reported"),
    ("Gen. Patton led", "General Patton led"),
    ("Col. Sanders founded", "Colonel Sanders founded"),
    ("Capt. Kirk commands", "Captain Kirk commands"),
    ("Sgt. York was brave", "Sergeant York was brave"),
    ("See you Mon. morning", "See you Monday morning"),
    ("Meeting on Tue. at 3", "Meeting on Tuesday at 3"),
    ("Tues. is busy", "Tuesday is busy"),
    ("Wed. schedule", "Wednesday schedule"),
    ("Thu. deadline", "Thursday deadline"),
    ("TGIF! Fri. party", "TGIF! Friday party"),
    ("Sat. brunch", "Saturday brunch"),
    ("Sun. service", "Sunday service"),
    ("Born in Jan. 1990", "Born in January 1990"),
    ("Feb. 14 is Valentine's", "February 14 is Valentine's"),
    ("Mar. madness", "March madness"),
    ("Apr. showers", "April showers"),
    ("Sep. 11 memorial", "September 11 memorial"),
    ("Sept. is lovely", "September is lovely"),
    ("Oct. Halloween", "October Halloween"),
    ("Nov. election", "November election"),
    ("Dec. holidays", "December holidays"),
    ("123 Main St. is here", "123 Main Street is here"),
    ("St. Peter was", "Saint Peter was"),
    ("St. Patrick's Day", "Saint Patrick's Day"),
    ("Park Ave. apartment", "Park Avenue apartment"),
    ("Oak Rd. closed", "Oak Road closed"),
    ("Sunset Blvd. famous", "Sunset Boulevard famous"),
    ("Apt. 5B available", "Apartment 5B available"),
    ("Meeting at 9 A.M. today", "Meeting at 9 A M today"),
    ("Dinner at 7 P.M. sharp", "Dinner at 7 P M sharp"),
    ("Year 2024 A.D. now", "Year 2024 A D now"),
    ("500 B.C. ancient", "500 B C ancient"),
    ("She has a Ph.D. degree", "She has a P H D degree"),
    ("John Smith, M.D. practices", "John Smith, M D practices"),
    ("Earned a B.A. last year", "Earned a B A last year"),
    ("Martin Luther King Jr. spoke", "Martin Luther King Junior spoke"),
    ("John Doe Sr. retired", "John Doe Senior retired"),
    ("Apples, oranges, etc. are fruits", "Apples, oranges, et cetera are fruits"),
    ("Team A vs. Team B", "Team A versus Team B"),
    ("Fruits, e.g. apples", "Fruits, for example apples"),
    ("One apple, i.e. the red one", "One apple, that is the red one"),
    ("No.", "No."),
    ("He said No.", "He said No."),
    ("10.0 in. long", "10.0 inch long"),
    ("Check in.", "Check in."),
    ("Log in. Now.", "Log in. Now."),
    ("He is 6 ft. tall", "He is 6 foot tall"),
    ("Ft. Lauderdale is sunny", "Ft. Lauderdale is sunny"),
    ("Add 8 oz. of sugar", "Add 8 ounce of sugar"),
    ("Wizard of Oz.", "Wizard of Oz."),
    ("A 2 lb. bag", "A 2 pound bag"),
    ("lb. is a unit", "lb. is a unit"),
    ("prof. smith teaches", "Professor smith teaches"),
    ("Prof. Smith teaches", "Professor Smith teaches"),
    ("dr. jones", "Doctor jones"),
    ("Dr. Jones", "Doctor Jones"),
    ("See Dr. Smith, please.", "See Doctor Smith, please."),
    ("Meeting Mon. at noon!", "Meeting Monday at noon!"),
    ("He has a Ph.D.", "He has a P H D"),
    ("On Mon., we meet", "On Monday, we meet"),
    ("123 Main St.", "123 Main Street"),
    ("456 Oak St. is here", "456 Oak Street is here"),
)


def test_legacy_english_abbreviation_pairs() -> None:
    for source, expected in EN_ABBREVIATION_CASES:
        assert prepare(source, config=ABBREVIATION_ONLY).spoken_text == expected, source


STREET_CONTEXTS = (
    "123 Main St.",
    "456 Oak St. is here",
    "100 N. Elm St.",
    "456 S Oak St.",
    "I live at 5 Park St.",
    "The shop on 5th St.",
)
SAINT_CONTEXTS = (
    "St. Patrick's Day",
    "St. Peter was an apostle",
    "The church of St. John",
    "St. Mary church",
    "Visit St. Louis",
    "St. Paul, Minnesota",
    "St. Petersburg is beautiful",
    "St. Augustine, Florida",
    "St. John's Church",
    "Born in 1850, St. Peter was influential",
    "St. Patrick celebrated his 50th birthday",
    "Move to St. Paul, MN 55101",
    "Visit 123 St. Louis Avenue",
    "I live on St. Patrick Street",
    "St. John, apartment 5",
    "123 N. St. Mary's Rd.",
    "St. Christopher",
    "Visit St.",
)


def test_street_contexts_never_become_saints() -> None:
    for source in STREET_CONTEXTS:
        result = prepare(source, config=ABBREVIATION_ONLY).spoken_text
        assert "Street" in result
        assert "Street Peter" not in result


def test_saint_contexts_never_become_streets() -> None:
    for source in SAINT_CONTEXTS:
        result = prepare(source, config=ABBREVIATION_ONLY).spoken_text
        assert "Saint" in result
        assert "Street " not in result


GUARDED_FALSE_POSITIVES = (
    "Literally because the thing was so big, and because multiple intel sources suggested it would be difficult to move around in.",
    "wandering around in.",
    "Wizard of Oz.",
    "Ft. Lauderdale",
    "The answer was no.",
    "Open the window to let the air in.",
    "Use version2 in. docs.",
    "ModelX5 in.",
    "5\nin.",
    "No.7",
    "No.\n7",
    "Vol.\n7",
)


def test_guarded_abbreviations_fail_closed() -> None:
    for source in GUARDED_FALSE_POSITIVES:
        assert prepare(source, config=ABBREVIATION_ONLY).spoken_text == source


def test_guarded_abbreviations_accept_same_line_numeric_context() -> None:
    for source, expected in (
        ("No. 7", "number 7"),
        ("Vol.\t7", "volume\t7"),
        ("5 in.", "5 inch"),
        ("10.0 ft.", "10.0 foot"),
        ("30,000.10 oz.", "30,000.10 ounce"),
        (".5 lb.", ".5 pound"),
    ):
        assert prepare(source, config=ABBREVIATION_ONLY).spoken_text == expected


def test_custom_abbreviation_public_lifecycle() -> None:
    reset_abbreviations("en")
    try:
        add_abbreviation("Drx.", "Doctor extra", language="en")
        assert has_abbreviation("Drx.", language="en")
        assert prepare("Drx.", config=ABBREVIATION_ONLY).spoken_text == "Doctor extra"
        assert prepare("Drx.", config=ABBREVIATION_ONLY).spoken_text == "Doctor extra"
        assert remove_abbreviation("Drx.", language="en") is True
        assert remove_abbreviation("Drx.", language="en") is False
        assert not has_abbreviation("Drx.", language="en")
    finally:
        reset_abbreviations("en")


def test_custom_abbreviation_case_and_language_isolation() -> None:
    reset_abbreviations()
    try:
        add_abbreviation("ABC", "letters", language="en", case_sensitive=True)
        assert prepare("ABC", config=ABBREVIATION_ONLY).spoken_text == "letters"
        assert prepare("abc", config=ABBREVIATION_ONLY).spoken_text == "abc"
        add_abbreviation("Drx.", "Docter extra", language="de")
        assert prepare("Drx.", config=ABBREVIATION_ONLY).spoken_text == "Drx."
    finally:
        reset_abbreviations()


def test_custom_abbreviation_punctuation_boundaries() -> None:
    assert prepare("(Dr.) Smith", config=ABBREVIATION_ONLY).spoken_text == "(Doctor) Smith"
    assert prepare('He said "etc."', config=ABBREVIATION_ONLY).spoken_text == 'He said "et cetera"'
    assert prepare("Dr.foo", config=ABBREVIATION_ONLY).spoken_text == "Dr.foo"


@pytest.mark.parametrize(
    ("config", "annotated"),
    [
        (None, False),
        (None, True),
        (ABBREVIATION_ONLY, False),
        (ABBREVIATION_ONLY, True),
    ],
    ids=("full", "full-annotated", "abbreviation-only", "abbreviation-only-annotated"),
)
def test_english_id_pronunciation_pipeline_and_source_mappings(
    config: PreparationConfig | None, annotated: bool
) -> None:
    result = prepare(
        ID_PRONUNCIATION_FIXTURE,
        language="en",
        config=config,
        use_spacy=False,
        annotations=ID_ANNOTATIONS if annotated else None,
    )

    assert result.spoken_text == ID_PRONUNCIATION_EXPECTED
    assert any(
        item.source == "ID" and item.rule == "abbr:I.D." for item in result.source_replacements
    )
    assert any(
        item.source == "I.D." and item.rule == "abbr:I.D." for item in result.source_replacements
    )
    assert any(
        item.source == "IDs" and item.rule == "abbr:IDs" for item in result.source_replacements
    )
    assert not any(item.rule == "sequence.biology" for item in result.source_replacements)
    assert result.protected_spans == ()
    assert result.reserved_spans == ()
    assert result.offset_map is not None
    edits = result.source_replacements
    assert edits == tuple(sorted(edits, key=lambda item: (item.source_start, item.output_start)))
    assert all(
        left.source_end <= right.source_start for left, right in zip(edits, edits[1:], strict=False)
    )

    reconstructed: list[str] = []
    cursor = 0
    for edit in edits:
        assert ID_PRONUNCIATION_FIXTURE[edit.source_start : edit.source_end] == edit.source
        assert result.spoken_text[edit.output_start : edit.output_end] == edit.replacement
        assert result.map_source_span(edit.source_start, edit.source_end) == (
            edit.output_start,
            edit.output_end,
        )
        reconstructed.extend(
            (ID_PRONUNCIATION_FIXTURE[cursor : edit.source_start], edit.replacement)
        )
        cursor = edit.source_end
    reconstructed.append(ID_PRONUNCIATION_FIXTURE[cursor:])
    assert "".join(reconstructed) == result.spoken_text


def test_english_id_dotted_card_is_protected_from_biomedical_recognition() -> None:
    source = "Bring your I.D. card."
    start = source.index("I.D.")
    result = prepare(
        source,
        language="en",
        protected_spans=[(start, start + len("I.D."))],
        use_spacy=False,
    )

    assert result.spoken_text == source
    assert [(span.start, span.end) for span in result.protected_spans] == [
        (start, start + len("I.D."))
    ]
    assert not any(item.rule == "sequence.biology" for item in result.source_replacements)


ENGLISH_LEXICAL_POSSESSIVE_CASES = (
    ("Threaten a SecUnit's client", "Threaten a SecUnit's client"),
    ("SecUnit’s client", "SecUnit’s client"),
    ("SecUnit", "SecUnit"),
    ("SecUnits", "SecUnits"),
    ("SecUnits' clients", "SecUnits' clients"),
    ("SecUnits’ clients", "SecUnits’ clients"),
    ("robot's client", "robot's client"),
    ("don't", "don't"),
    ("O'Connor", "O'Connor"),
    ("MedBot's client", "MedBot's client"),
    ("“MedBot's” client", "“MedBot's” client"),
    ("(MedBot's),", "(MedBot's),"),
    ("MedBot's, MedBot’s.", "MedBot's, MedBot’s."),
    ("MedBot's", "MedBot's"),
)


@pytest.mark.parametrize("language", ("en", "en-us", "en-GB"))
@pytest.mark.parametrize(("source", "expected"), ENGLISH_LEXICAL_POSSESSIVE_CASES)
def test_english_lexical_possessives_remain_unchanged(
    language: str, source: str, expected: str
) -> None:
    result = prepare(source, language=language, use_spacy=False)

    assert result.source_text == source
    assert result.spoken_text == expected
    assert result.source_replacements == ()


@pytest.mark.parametrize(
    "adapter", (prepare_for_kokorog2p, prepare_for_piperg2p), ids=("kokoro", "piper")
)
@pytest.mark.parametrize(
    "source",
    (
        "Threaten a SecUnit's client",
        "SecUnit’s client",
        "SecUnits' clients",
        "robot's client",
        "don't",
        "O'Connor",
        "MedBot's client",
    ),
)
def test_english_lexical_possessives_survive_g2p_adapters(adapter, source: str) -> None:
    result = adapter(source, language="en")

    assert result.source_text == source
    assert result.spoken_text == source
    assert result.source_replacements == ()


@pytest.mark.parametrize("generic_mode", ("known_only", "conservative_unknown", "spell_unknown"))
@pytest.mark.parametrize("generic_case", ("upper", "lower"))
@pytest.mark.parametrize("fallback_mode", ("preserve", "spell"))
def test_unknown_mixed_case_possessives_survive_policy_modes(
    generic_mode: str, generic_case: str, fallback_mode: str
) -> None:
    source = "SecUnit's client MedBot's"
    result = prepare(
        source,
        language="en",
        generic_acronym_mode=generic_mode,
        generic_acronym_case=generic_case,
        sequence_fallback_mode=fallback_mode,
        use_spacy=False,
    )

    assert result.spoken_text == source
    assert result.source_replacements == ()


def test_english_lexical_possessives_respect_annotations_profiles_and_protection() -> None:
    source = "SecUnit's client"
    start = source.index("SecUnit's")
    end = start + len("SecUnit's")
    annotation = TokenAnnotation(start, end, text="SecUnit's", pos="PROPN")
    unrelated_profile = SpeechProfile(
        "unrelated-glossary", glossary=(GlossaryEntry("Elsewhere", "somewhere else"),)
    )
    result = prepare(source, language="en", profile=unrelated_profile, annotations=(annotation,))

    assert result.spoken_text == source
    assert result.source_replacements == ()

    possessive_profile = SpeechProfile(
        "possessive-positive-control",
        glossary=(GlossaryEntry("SecUnit", "security unit", case_sensitive=True),),
    )
    expanded = prepare(source, language="en", profile=possessive_profile, use_spacy=False)
    assert expanded.spoken_text == "security unit's client"
    assert [(item.source, item.replacement) for item in expanded.source_replacements] == [
        ("SecUnit", "security unit")
    ]

    protected = prepare(
        source,
        language="en",
        profile=possessive_profile,
        protected_spans=((start, end),),
        use_spacy=False,
    )
    assert protected.spoken_text == source
    assert not any(
        item.source_start < end and start < item.source_end
        for item in protected.source_replacements
    )


def test_explicit_symbol_removal_keeps_its_documented_possessive_behavior() -> None:
    source = "Threaten a SecUnit's client"
    result = prepare(source, language="en", symbol_mode="remove", use_spacy=False)

    assert result.spoken_text == "Threaten a SecUnit s client"
    assert [(item.source, item.replacement, item.rule) for item in result.source_replacements] == [
        ("'", " ", "symbol.remove")
    ]


def test_english_lexical_possessive_does_not_change_non_english_baseline() -> None:
    source = "MedBot's client"

    assert prepare(source, language="de", use_spacy=False).spoken_text == source


def test_unchanged_english_possessive_has_identity_source_mapping() -> None:
    source = "MedBot's client"
    result = prepare(source, language="en", use_spacy=False)
    start = source.index("MedBot's")
    end = start + len("MedBot's")

    assert result.source_replacements == ()
    assert result.offset_map.map_source_span(start, end) == (start, end)
    for bias in ("left", "right"):
        assert result.offset_map.source_to_output(start, bias=bias) == start
        assert result.offset_map.source_to_output(end, bias=bias) == end


def test_english_possessive_mapping_survives_an_earlier_abbreviation_expansion() -> None:
    source = "ID before MedBot's client"
    result = prepare(source, language="en", use_spacy=False)
    start = source.index("MedBot's")
    end = start + len("MedBot's")
    mapped_start, mapped_end = result.offset_map.map_source_span(start, end)

    assert result.spoken_text == "I D before MedBot's client"
    assert result.spoken_text[mapped_start:mapped_end] == source[start:end]
    for bias in ("left", "right"):
        assert result.offset_map.source_to_output(start, bias=bias) == mapped_start
        assert result.offset_map.source_to_output(end, bias=bias) == mapped_end
    assert [(item.source, item.replacement, item.rule) for item in result.source_replacements] == [
        ("ID", "I D", "abbr:I.D.")
    ]


@pytest.mark.parametrize(
    ("config", "annotated"),
    [
        (None, False),
        (None, True),
        (ABBREVIATION_ONLY, False),
        (ABBREVIATION_ONLY, True),
    ],
    ids=("full", "full-annotated", "abbreviation-only", "abbreviation-only-annotated"),
)
def test_english_id_pronunciation_respects_explicit_id_override(
    config: PreparationConfig | None, annotated: bool
) -> None:
    reset_abbreviations("en")
    try:
        add_abbreviation("ID", "I D", language="en", case_sensitive=True)
        result = prepare(
            ID_PRONUNCIATION_FIXTURE,
            language="en",
            config=config,
            use_spacy=False,
            annotations=ID_ANNOTATIONS if annotated else None,
        )
        assert result.spoken_text == ID_PRONUNCIATION_EXPECTED
        assert any(item.rule == "abbr:ID" for item in result.source_replacements)
        assert not any(item.rule == "sequence.biology" for item in result.source_replacements)
    finally:
        reset_abbreviations("en")

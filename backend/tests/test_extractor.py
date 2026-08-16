from app.parsing.extractor import _avg_token_length, _is_well_spaced

GARBLED_EDUCATION = (
    "AssamDonBoscoUniversity Dec2020-June2024, "
    "BachelorofTechnologyinComputerScienceEngineering(GPA:7.97/10) Guwahati,Assam"
)

NORMAL_EDUCATION = (
    "Bachelor of Technology, Computer Science Engineering, "
    "Assam Don Bosco University, Guwahati, Assam, GPA 7.97/10"
)


def test_word_merged_pdf_text_is_flagged_as_poorly_spaced():
    assert _avg_token_length(GARBLED_EDUCATION) > 12
    assert _is_well_spaced(GARBLED_EDUCATION) is False


def test_normally_spaced_text_passes():
    assert _avg_token_length(NORMAL_EDUCATION) <= 12
    assert _is_well_spaced(NORMAL_EDUCATION) is True


def test_empty_text_is_not_well_spaced():
    assert _is_well_spaced("") is False
    assert _is_well_spaced("   ") is False

"""Reviewed Sinhala wording for validated Indices and Logarithms templates."""

from . import manual


STATEMENTS = {
    "product": "සුළු කරන්න: {base}^{m} × {base}^{n}",
    "quotient": "සුළු කරන්න: {base}^{m} ÷ {base}^{n}",
    "power": "සුළු කරන්න: ({base}^{m})^{n}",
    "tolog": "{base}^{m} = {n} ලඝුගණක ස්වරූපයෙන් ලියන්න.",
    "toindex": "log_{base} {n} = {m} දර්ශක ස්වරූපයෙන් ලියන්න.",
    "logvalue": "log_{base} {n} හි අගය සොයන්න.",
    "logsum": "log_{base} {big_m} + log_{base} {big_n} හි අගය සොයන්න.",
    "logdiff": "log_{base} {big_m} - log_{base} {big_n} හි අගය සොයන්න.",
    "logpower": "log_{base} ({inner}^{n}) හි අගය සොයන්න.",
}

FEEDBACK_PREFIXES = {
    "MULTIPLIED_EXPONENTS": "ඔබ දර්ශක ගුණ කර ඇත. එකම පාදයක බල ගුණ කිරීමේදී දර්ශක එකතු කරන්න.",
    "MULTIPLIED_BASES": "ඔබ පාද ගුණ කර ඇත. දර්ශක එකතු කළද පාදය එලෙසම තබන්න.",
    "SUBTRACTED_EXPONENTS": "ඔබ දර්ශක අඩු කර ඇත. ගුණ කිරීමේ නියමයේදී අඩු නොකර එකතු කරන්න.",
    "ADDED_EXPONENTS": "ඔබ දර්ශක එකතු කර ඇත. එකම පාදයක බල බෙදීමේදී දර්ශක අඩු කරන්න.",
    "DIVIDED_EXPONENTS": "ඔබ දර්ශක බෙදූ බවක් පෙනේ. පාද බෙදීමේ නියමයේදී දර්ශක අඩු කරන්න.",
    "DIVIDED_BASES": "ඔබ පාද බෙදින්න තිබුණා. එකම පාදය එලෙසම තබා දර්ශක පමණක් වෙනස් කරන්න.",
    "ADDED_EXPONENTS_POWER": "ඔබ දර්ශක එකතු කර ඇත. බලයක් බලයක් මත ඇති විට දර්ශක ගුණ කරන්න.",
    "EXPONENT_AS_MULTIPLIER": "ඔබ පිටත දර්ශකය ගුණ කිරීමක් ලෙස සලක ඇත. බලයක බලයක් යනු නැවත නැවත ගුණ කිරීමයි.",
    "POWER_ONLY_ON_EXPONENT": "ඔබ දර්ශකය පමණක් පිටත බලයට ඔසවා ඇත. මුළු පාද බලයම ඔසවනු ලබන බැවින් දර්ශක ගුණ කරන්න.",
    "LOG_BASE_AND_NUMBER_SWAPPED": "ලඝුගණක පාදය සහ අන්තරගත සංඛ්‍යාව හුවමාරු කර ඇත.",
    "LOG_BASE_AND_RESULT_SWAPPED": "දර්ශකය ලඝුගණකයේ පාදය ලෙස භාවිත කර ඇත.",
    "LOG_NUMBER_AND_RESULT_SWAPPED": "අන්තරගත සංඛ්‍යාව සහ ලඝුගණකයේ පිළිතුර හුවමාරු කර ඇත.",
    "INDEX_BASE_AND_EXPONENT_SWAPPED": "පාදය සහ දර්ශකය දර්ශක ස්වරූපයට ලිවීමේදී හුවමාරු කර ඇත.",
    "INDEX_BASE_AND_VALUE_SWAPPED": "ලඝුගණක අන්තරගත සංඛ්‍යාව දර්ශක ස්වරූපයේ පාදය ලෙස භාවිත කර ඇත.",
    "INDEX_EXPONENT_AND_VALUE_SWAPPED": "ලඝුගණක අන්තරගත සංඛ්‍යාව දර්ශක ලෙස භාවිත කර ඇත.",
    "DIVIDED_VALUE_BY_BASE": "අන්තරගත සංඛ්‍යාව පාදයෙන් බෙදූ නමුත් ලඝුගණකයක් ප්‍රශ්න කරන්නේ කුමන බලයෙන් පාදය ලැබේද යන්නයි.",
    "SUBTRACTED_BASE_FROM_VALUE": "අන්තරගත සංඛ්‍යාවෙන් පාදය අඩු කර ඇත. කුමන බලයකින් පාදය අන්තරගත සංඛ්‍යාව ලබාදෙන්නේද යන්න සොයන්න.",
    "COUNTED_MULTIPLICATION_SIGNS": "ගුණ කිරීමේ ලකුණු ගණනය කළ නමුත් ගුණන ලද පාද සංඛ්‍යාව ගණනය කළ යුතුය.",
    "LOG_OF_SUM": "එක් ලඝුගණකය තුළ සංඛ්‍යා එකතු කර ඇත. ලඝුගණක එකතු කිරීමේදී අන්තරගත සංඛ්‍යා ගුණ කෙරේ.",
    "MULTIPLIED_LOG_VALUES": "ලඝුගණක අගයන් ගුණ කර ඇත. එකම පාදයක් සහිත ලඝුගණක එකතු කිරීමේදී අගයන් එකතු කරන්න.",
    "LOGS_IGNORED_NUMBERS_ADDED": "ලඝුගණක අතහැර සංඛ්‍යා එකතු කර ඇත. පළමුව එක් එක් ලඝුගණකයේ අගය සොයා ඉන්පසු එකතු කරන්න.",
    "LOG_OF_DIFFERENCE": "එක් ලඝුගණකය තුළ සංඛ්‍යා අඩු කර ඇත. ලඝුගණක අඩු කිරීමේදී අන්තරගත සංඛ්‍යා බෙදිය යුතුය.",
    "DIVIDED_LOG_VALUES": "ලඝුගණක අගයන් බෙදූ නමුත් ලඝුගණක වෙනස අගයන් අඩු කිරීමෙන් සෙවිය යුතුය.",
    "LOGS_IGNORED_NUMBERS_DIVIDED": "ලඝුගණක අතහැර සංඛ්‍යා බෙදූ ඇත. පළමුව එක් එක් ලඝුගණකය සොයා ඉන්පසු අගයන් අඩු කරන්න.",
    "LOG_RAISED_TO_POWER": "ලඝුගණක අගය බලයට ඔසවා ඇත. බල නියමය මඟින් බලය ගුණකයක් ලෙස ලඝුගණකයට ඉදිරියෙන් ලියනු ලැබේ.",
    "POWER_ADDED_TO_LOG": "බලය ලඝුගණකයට එකතු කර ඇත. බල නියමයට අනුව බලය ලඝුගණක අගයෙන් ගුණ කෙරේ.",
    "POWER_IGNORED": "ලඝුගණකය තුළ ඇති බලය නොසලකා හැර ඇත. බලය ගුණකයක් ලෙස ඉදිරියෙන් ලියන්න.",
}

RECOMMENDATIONS = {
    "MULTIPLIED_EXPONENTS": "2^2 × 2^3 සටහන් වශයෙන් 2x2x2x2x2 ලෙස ලියා දර්ශක එකතු කරන ආකාරය පෙන්වන්න.",
    "MULTIPLIED_BASES": "පාදය එලෙසම තබා දර්ශක එකතු කිරීම පෙන්වන උදාහරණයක් ලියන්න.",
    "SUBTRACTED_EXPONENTS": "ගුණ කිරීමේ නියමය සහ බෙදීමේ නියමය පැහැදිලි කිරීමට කෙටි උදාහරණ දෙකක් සංසන්දනය කරන්න.",
    "ADDED_EXPONENTS": "6^5 / 6^2 භාගයකින් ලියා සාධක කපා දර්ශක අඩු කරන ආකාරය පෙන්වන්න.",
    "DIVIDED_EXPONENTS": "පදා බෙදීමේදී සාධක කපා දර්ශක අඩු කරන නමුත් බෙදන ප්‍රවේශය නොවන බව පෙන්වන්න.",
    "DIVIDED_BASES": "සාධක කපා පාදය එලෙසම තබා දර්ශක පමණක් වෙනස් වන ආකාරය පෙන්වන්න.",
    "ADDED_EXPONENTS_POWER": "(2^3)^2 = 2^3 × 2^3 = 2^6 ලෙස ලියා දර්ශක ගුණ කරන ආකාරය පෙන්වන්න.",
    "EXPONENT_AS_MULTIPLIER": "(2^3)^2 2^3 × 2^3 බවත් 2 × 2^3 නොවන බවත් පෙන්වන්න.",
    "POWER_ONLY_ON_EXPONENT": "(2x2x2) × (2x2x2) ලෙස ලියා මුළු පාද බලයම ගුණ කරන නියමය පැහැදිලි කරන්න.",
    "LOG_BASE_AND_NUMBER_SWAPPED": "පාදය, අන්තරගත සංඛ්‍යාව සහ පිළිතුර වෙන් වෙන් වර්ණකයෙන් හඳුනාගන්න.",
    "LOG_BASE_AND_RESULT_SWAPPED": "ලඝුගණකයේ පිළිතුර දර්ශක බවත් පාදය දර්ශකයේ පාදයම බවත් පුහුණු කරන්න.",
    "LOG_NUMBER_AND_RESULT_SWAPPED": "log_2 32 = 5 යනුවෙන් කියවන්නේ 2^5 = 32 බව පෙන්වන්න.",
    "INDEX_BASE_AND_EXPONENT_SWAPPED": "log_3 81 = 4 හි කුඩා පාදය 3 දර්ශක ස්වරූපයේ පාදය බව පෙන්වන්න.",
    "INDEX_BASE_AND_VALUE_SWAPPED": "ලඝුගණකයේ අන්තරගත සංඛ්‍යාව නිපදවන අගය බවත් පාදය නොවන බවත් පැහැදිලි කරන්න.",
    "INDEX_EXPONENT_AND_VALUE_SWAPPED": "ලඝුගණකයේ පිළිතුර දර්ශකය බව නිතර නිතර පුහුණු කරන්න.",
    "DIVIDED_VALUE_BY_BASE": "ප්‍රශ්නය “පාදය කුමන බලයට ඔසවිය යුතුද?” ලෙස කියවන්න.",
    "SUBTRACTED_BASE_FROM_VALUE": "පාදවල බලයන්ගෙන් සමන්විත වගුවක් සාදා ලඝුගණක අගය ආපසු කියවන්න.",
    "COUNTED_MULTIPLICATION_SIGNS": "2x2x2x2x2 හි ‘×’ ලකුණු නොව ගුණිතයන් ගණනය කරන ලෙස පෙන්වන්න.",
    "LOG_OF_SUM": "log_2 4 + log_2 8 යන අගය 5 ලෙසත් log_2 (4 + 8) නොවන බවත් පෙන්වන්න.",
    "MULTIPLIED_LOG_VALUES": "ලඝුගණකවල අගයන් පළමුව සොයා ඉන්පසු එකතු කරන්න.",
    "LOGS_IGNORED_NUMBERS_ADDED": "ලඝුගණක ලකුණ අතැහැරීමට පටන් නොගත් අවස්ථා සමඟ පුහුණු කරන්න.",
    "LOG_OF_DIFFERENCE": "log_2 32 - log_2 4 = log_2 (32/4) බව කෙටි උදාහරණයකින් පෙන්වන්න.",
    "DIVIDED_LOG_VALUES": "ලඝුගණක දෙක ආරම්භයේ සොයා ඉන්පසු අගයන් අඩු කරන පුහුණුව දෙන්න.",
    "LOGS_IGNORED_NUMBERS_DIVIDED": "ලඝුගණක අතහැර සංඛ්‍යා බෙදන දෝෂය පෙන්වා නිවැරදි ක්‍රමය පුහුණු කරන්න.",
    "LOG_RAISED_TO_POWER": "log_2 (4^3) යනු log_2 4 එකතු කිරීම් තුනක් බව පෙන්වන්න.",
    "POWER_ADDED_TO_LOG": "බල නියමය විධිමත් ලෙස නැවත නැවත එකතු කිරීමෙන් ගුණ කිරීමක් ලෙස පෙන්වන්න.",
    "POWER_IGNORED": "බල නියමය සහ කුඩා සංඛ්‍යා උදාහරණ මගින් බලය ගුණකයක් ලෙස ගෙන ඒම පුහුණු කරන්න.",
}


def _statement(question):
    try:
        law, base, m, n = manual._parse_source(question.source_expression)
    except (ValueError, AttributeError):
        return None
    values = {"base": base, "m": m, "n": n}
    if law in ("logsum", "logdiff"):
        values["big_m"] = base ** m
        values["big_n"] = base ** n
    if law == "logpower":
        values["inner"] = base ** m
    return STATEMENTS[law].format(**values)


def _explanation(question):
    try:
        law, base, m, n = manual._parse_source(question.source_expression)
    except (ValueError, AttributeError):
        return None
    if law == "product":
        return f"එකම පාදයක් ඇති බැවින් දර්ශක එකතු කරන්න: {m} + {n} = {m + n}. පිළිතුර {base}^{m + n} වේ."
    if law == "quotient":
        return f"එකම පාදයක් ඇති බැවින් දර්ශක අඩු කරන්න: {m} - {n} = {m - n}. පිළිතුර {base}^{m - n} වේ."
    if law == "power":
        return f"බලයක් බලයක් මත ඇති බැවින් දර්ශක ගුණ කරන්න: {m} × {n} = {m * n}. පිළිතුර {base}^{m * n} වේ."
    if law == "tolog":
        return f"{base}^{m} = {n} යන්නෙහි දී පාදය {base} ලඝුගණකයේ පාදය, අන්තරගත සංඛ්‍යාව {n}, පිළිතුර {m}. එබැවින් log_{base} {n} = {m} වේ."
    if law == "toindex":
        return f"log_{base} {n} = {m} යන්නෙහි දී පාදය {base}, පිළිතුර {m} දර්ශකය, අන්තරගත සංඛ්‍යාව {n} වේ. එබැවින් {base}^{m} = {n} වේ."
    if law == "logvalue":
        return f"log_{base} {n} ප්‍රශ්න කරන්නේ කුමන දර්ශකයෙන් {base} මඟින් {n} ලැබේද යන්නයි. {base}^{m} = {n}, එබැවින් පිළිතුර {m} වේ."
    if law == "logsum":
        return f"log_{base} {base ** m} = {m} සහ log_{base} {base ** n} = {n}. ඉන්පසු {m} + {n} = {m + n}."
    if law == "logdiff":
        return f"log_{base} {base ** m} = {m} සහ log_{base} {base ** n} = {n}. ඉන්පසු {m} - {n} = {m - n}."
    if law == "logpower":
        return f"බල නියමය: log_{base} ({base ** m}^{n}) = {n} × log_{base} {base ** m} = {n} × {m} = {m * n}."
    return None


def presentation_text(field, text, question=None, misconception=None):
    if field in {"recommendation", "action", "corrective_guidance", "teaching_recommendation"}:
        return RECOMMENDATIONS.get(misconception) if misconception else {
            "Keep applying the same procedure carefully.": "එම ක්‍රමයම සැලකිල්ලෙන් භාවිත කරන්න.",
            "Compare each step with the worked solution.": "එක් එක් පියවර විසඳුම සමඟ සසඳන්න.",
            "Review the worked solution.": "පියවර සහිත විසඳුම නැවත බලන්න.",
        }.get(text)
    if question is None:
        return None
    try:
        manual.validate_question(question)
    except (ValueError, TypeError, AttributeError):
        return None

    translated_statement = _statement(question)
    translated_explanation = _explanation(question)
    if text == question.statement:
        return translated_statement
    if text == question.explanation:
        return translated_explanation
    if text == "Correct. " + question.explanation:
        return "නිවැරදියි. " + translated_explanation
    if text == "Incorrect answer. " + question.explanation:
        return "පිළිතුර වැරදියි. " + translated_explanation
    if misconception and text == manual.feedback(question, misconception):
        prefix = FEEDBACK_PREFIXES.get(misconception)
        if prefix:
            return prefix + " " + translated_explanation
    return None


def validate_translation(field, source, translated, question=None):
    misconception = None
    if field in {"feedback", "explanation", "statement"}:
        if question is not None:
            for code in manual.MISCONCEPTIONS:
                if source == manual.feedback(question, code):
                    misconception = code
                    break
    if field in {"recommendation", "action", "corrective_guidance", "teaching_recommendation"}:
        if question is not None:
            for code in manual.MISCONCEPTIONS:
                if source == manual.teaching_recommendation(code):
                    misconception = code
                    break
    expected = presentation_text(
        field, source, question=question, misconception=misconception
    )
    return expected is not None and translated == expected

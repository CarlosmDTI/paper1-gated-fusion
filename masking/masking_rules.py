"""Rules used to prepare the clinical text of the study.

This file contains only the regular-expression dictionary and the two functions
that apply it. It contains no patient data. The rules were written from the
clinical terminology of the target conditions; they were not adjusted using the
performance of any model on the validation or test sets.

1. limpiar_informe(text): removes fragments of radiology reports that sometimes
   appear in the free-text indication field (they describe the image findings,
   not the clinical context).
2. enmascarar(text): replaces explicit mentions of the target diseases (and of
   conservative related terms such as COPD history or "edema") with [MASK].
   Ambiguous abbreviations (HF, CAP, HAP, PE) are masked only in uppercase or,
   for "pe", in a diagnostic context ("r/o pe", "?pe", ...).

Both functions are deterministic functions of each text, so the same rules apply
to the training, validation and test texts.
"""
import re

MASK_TOKEN = '[MASK]'

# ---------- 1. Removal of radiology-report fragments ----------
CORTE_INFORME = re.compile(
    r'\b(?:radiographs?|chest|film|study|exam)\b[^.]{0,80}?\b(?:was|were)\s+(?:reviewed|compared)'
    r'|\bcomparisons?\b|\b(?:was|were)\s+compared\b'
    r'|\bheart\s+size\b|\bcardiac\s+silhouette\b|\bcardiomediastinal\b|\bmediastinal\s+silhouette\b'
    r'|\bchest\s+radiographs?\s*:'
    # findings language when a report is pasted without a comparison sentence
    r'|\bthere\s+(?:is|are)\s+(?:no\b|(?:an?\s+)?(?:mild|moderate|small|large|severe|slight|low|interval|new|trace|tiny)\b)'
    r'|\bthe\s+lungs?\s+(?:are|is)\s+clear\b|\b(?:tip|tips)\s+(?:is|are|terminates?|projects?)\b'
    r'|\bin\s+(?:standard|good|appropriate|satisfactory)\s+position\b'
    # additional formats: "Compared with ___", technique headers, "heart is enlarged"
    r'|\bcompared\s+(?:with|to)\b'
    r'|\bchest\s*,\s*(?:single|two|pa|ap|portable|frontal)\b|\b(?:pa|ap)\s+and\s+lateral\s+chest\b'
    r'|\bthe\s+heart\s+is\s+(?:enlarged|normal)\b', re.IGNORECASE)
CORTE_DURO = re.compile(r'\brecommendation\(s\)\s*:', re.IGNORECASE)   # block header: cut right there


def limpiar_informe(texto):
    d = CORTE_DURO.search(texto)
    if d:
        texto = texto[:d.start()].rstrip()
    m = CORTE_INFORME.search(texto)
    if not m:
        return texto
    previo = texto[:m.start()]
    fin = max(previo.rfind('.'), previo.rfind('\n'))   # back to the end of the previous sentence
    return (previo[:fin + 1] if fin >= 0 else previo).rstrip()


# ---------- 2. Keyword masking ----------
# Case-insensitive except ambiguous abbreviations, marked with (?-i:XX).
KEYWORDS = {
 'Insuf_Cardiaca': [   # heart failure
    r'congestive\s+heart\s+failure', r'heart\s+failure', r'cardiac\s+failure', r'congestive', r'\w{0,2}chf\w*', r'hfref', r'hfpef', r'(?-i:HF)',
    r'cardiomyopath\w*', r'pulm\w*\.?\s+(?:o)?edema', r'edema', r'fluid\s+overload', r'volume\s+overload', r'decompensat\w*'],
 'Infeccion_Pulmonar': [   # pulmonary infection
    r'\w*pneumon\w*', r'pna\w*', r'(?-i:CAP)', r'(?-i:HAP)', r'vap', r'infect\w*', r'sepsis', r'septic',
    r'influenza', r'flu', r'bronchiolitis', r'bronchitis', r'empyema', r'abscess\w*', r'consolidat\w*'],
 'Obstructiva_EPOC_Asma': [   # COPD / asthma
    r'copd', r'coad', r'aecopd', r'emphysema', r'asthma\w*', r'chronic\s+obstructive', r'obstructive\s+(?:lung|airway)',
    r'bronchospasm', r'wheez\w*', r'reactive\s+airway'],
 'Embolia_Pulmonar': [   # pulmonary embolism
    r'pulm\w*\.?\s+embol\w*', r'(?-i:PEs?)', r'dvts?', r'vte', r'ctpa', r'\w*embol\w*',
    r'thromboembol\w*', r'thrombo\w*', r'infarct\w*', r'clot\w*'],
}


def compilar(lst):
    return re.compile(r'(?<![A-Za-z])(?:' + '|'.join(lst) + r')(?![A-Za-z])', re.IGNORECASE)


PATRON_TODO = compilar(sum(KEYWORDS.values(), []))

# lowercase 'pe' is ambiguous: masked only in a diagnostic context ("r/o pe", "?pe", "eval for pe"...)
PE_CONTEXTO = re.compile(r'(\b(?:r/o|rule\s+out|eval(?:uate|uation)?\s+for|concern\s+for|c/f|\?)\s*)(pes?)(?![A-Za-z])', re.IGNORECASE)


def enmascarar(texto):
    texto = PATRON_TODO.sub(MASK_TOKEN, texto)
    return PE_CONTEXTO.sub(lambda m: m.group(1) + MASK_TOKEN, texto)


if __name__ == '__main__':
    ejemplos = ['r/o PNA, history of COPD', 'CHF exacerbation with pulmonary edema', 'eval for pe',
                'Shortness of breath. Chest radiograph was compared with prior. Heart size is normal.']
    for e in ejemplos:
        print(repr(e), '->', repr(enmascarar(limpiar_informe(e))))

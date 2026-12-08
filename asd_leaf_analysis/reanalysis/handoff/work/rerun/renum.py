"""Step codes L1 … L7 → 1 … 7 (user request 8 Dec 2026). Leaf positions L3, L5, LL are kept.
ren(text) works on any text; sheet names: sheet_name()."""
import re
C = r'L((?:10|[1-9])(?:\.[1-9])?)'
SHEET = {'L1': 'Step 1', 'L1.1': 'Step 1.1', 'L2': 'Step 2', 'L3': 'Step 3', 'L4': 'Step 4', 'L4.1': 'Step 4.1', 'L4_RedEdge': 'Step 4 RedEdge', 'L4.1_Formulas': 'Step 4.1 Formulas',
         'L5.1': 'Step 5.1', 'L5.1_Strata': 'Step 5.1 Strata', 'L5.2': 'Step 5.2', 'L5.3': 'Step 5.3', 'L5.4': 'Step 5.4', 'L5.5': 'Step 5.5', 'L5.6': 'Step 5.6', 'L5.7': 'Step 5.7',
         'L6': 'Step 6', 'L7': 'Step 7', 'L5.1_Formulas': 'Step 5.1 Formulas', 'L7_Formulas': 'Step 7 Formulas', 'L1.1_per_leaf': 'Step 1.1 per leaf',
         'L4_values': 'Step 4 values', 'L5.1_Curves': 'Step 5.1 Curves', 'L5_features': 'Step 5 features', 'L5.7_Projections': 'Step 5.7 Projections',
         'L6_OOF': 'Step 6 OOF', 'L7_Predictions': 'Step 7 Predictions'}

def ren(t):
    if not t or 'L' not in t:
        return t
    # sheet names written in text (e.g. "sheet L5.4", "Sheet: L7_Formulas")
    for old in sorted(SHEET, key=len, reverse=True):
        if '_' in old:
            t = t.replace(old, SHEET[old])
    # ranges: "L1–L7", "L5.2–L5.6"
    t = re.sub(r'(Steps? |steps? )?' + C + r'(\s?[–-]\s?)' + C + r'(?![\d.]*\d)',
               lambda m: (m.group(1) or 'steps ') + m.group(2) + m.group(3) + m.group(4), t)
    # "Table L5.4.1", "Figure L7.2", "sheet L5.4", "Step L5.2", "Steps L5.6"
    t = re.sub(r'\b(sheet|Sheet|sheets|Sheets|Sheet:|sheets:) ' + C + r'(?=[\s.,;:)\]/–-]|$)', lambda m: m.group(1) + ' Step ' + m.group(2), t)
    t = re.sub(r'\b(Table|Figure|Fig\.|Step|Steps|step|steps|Steps:) ' + C + r'(?=[\s.,;:)\]/–-]|$)',
               lambda m: m.group(1) + ' ' + m.group(2), t)
    t = re.sub(r'\b(Table|Figure) L(\d(?:\.\d)+)', r'\1 \2', t)
    # step codes with a decimal are never leaf positions
    t = re.sub(r'(?<![A-Za-z0-9_/])L([1-8]\.[1-9])(?![\d])', r'step \1', t)
    # bare L1, L2, L4, L6, L7, L8 are steps (leaf positions here are L3, L5, LL)
    t = re.sub(r'(?<![A-Za-z0-9_/])L(10|[124678])(?![\d\w]|\.\d)', r'step \1', t)
    t = re.sub(r'(?<![A-Za-z0-9_/])L9(?![\d\w]|\.\d)', r'step 9', t)
    # bare L3 / L5 only in step contexts
    t = re.sub(r'(?<![A-Za-z0-9_/])L([35])(?= results| –| -|:| \(pre| \(smooth| [Pp]re-processing)', r'step \1', t)
    t = re.sub(r'→ L([35])\b(?!, L| and L)', r'→ step \1', t)
    t = re.sub(r'\(L([35])(?=[),]| and)(?!, L| and L)', r'(step \1', t)
    t = re.sub(r'\b([Ii]n|[Oo]f|[Ff]rom|[Aa]fter|[Bb]efore|[Ss]ee|[Bb]y|[Tt]o|[Aa]t) L([35])\b(?!,| and| or| leaves| leaf)', r'\1 step \2', t)
    t = t.replace('After L3, beside', 'After step 3, beside')
    # lists that continue after a step: "step 4, step 4.1, L5, L6"
    for _ in range(4):
        t = re.sub(r'(steps? [\d.]*\d(?:, | and | or ))L((?:10|[1-9])(?:\.[1-9])?)(?![\d\w]|\.\d)', r'\1step \2', t)
    # tidy: capital letter at the start of a sentence, title or cell
    t = re.sub(r'(^|[.!?]\s+|\n|• |– )(step|steps) ', lambda m: m.group(1) + m.group(2).capitalize() + ' ', t)
    for _ in range(6):                                    # in a list of sheets every step is a sheet name: 'Step 1'
        t = re.sub(r'(Sheets?:[^\n]*?)\bstep (\d)', r'\1Step \2', t)
    t = t.replace('step step ', 'step ').replace('Step step ', 'Step ').replace('steps step ', 'steps ')
    return t

LEFT = re.compile(r'(?<![A-Za-z0-9_/])L(?:10|[1-9])(?:\.[1-9]\d?)?(?![\d])')
def leftovers(t):
    """step-like codes still present (for checking); leaf positions L3/L5 are reported too and must be looked at"""
    return LEFT.findall(t or '')

if __name__ == '__main__':
    tests = ['Step L5.2 – Effective ranges', 'L7 results: Task A', 'Steps L1–L7 (with L1.1 and L4.1)', 'Leaf positions L3, L5 and LL kept',
             'the OW (38 first-derivative bands, L5.2)', 'sheet L5.4', 'Table L5.4.1 – Features', '(L5.6, L5.7)', 'L4 – The vegetation indices',
             'Steps L5.6–L5.7 – JM distance', 'leaf L3 vs L5', 'After L6; the only use', 'Sheet: L7_Formulas', 'in L5.4 ReliefF', 'L3 results: smoothing',
             'by leaf position (L3, L5, LL)', 'Step L3 – Pre-processing', 'L1 results: grades', 'z-score inside the steps (L5.2 CARS–PLS, L5.5 VIF)',
             'L8 calendar and crop baseline; L9 leaf–canopy link; L10 pre-symptomatic', 'Leaf table and the checked spectra → L1.1, L2.',
             'Splice-corrected 1-nm spectra → L3 (all later steps use the corrected spectra).', 'spectra → L4, L4.1, L5, L6.',
             'Feeds L1.1 (detector joins), L2 (split) and L3 (pre-processing).', 'After L3; the indices enter L5.1', '400–2400 nm (L3) for the 48 indices',
             'test leaves are used once at L7. No step', 'reflectance (L3, L4.1); the 51', 'Description after L3 (all leaves); not used',
             'One grade-5 leaf (2026-03-03, plot 13, L3): reflectance', 'leaf position (L3, L5, LL): reflectance', 'Leaf positions L3, L5 and LL kept',
             'leaves L3, L5 and the lowest green leaf (LL); one spectrum', 'Leaf position other than L3, L5, LL removed', 'grade 5 on L3 and L5 leaves']
    for s in tests:
        print(f'{s!r:55} → {ren(s)!r}')

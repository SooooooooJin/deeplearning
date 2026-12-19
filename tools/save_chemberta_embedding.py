import torch
from transformers import AutoTokenizer, AutoModel
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

MODEL = 'DeepChem/ChemBERTa-77M-MLM'
REVISION = 'ed8a5374f2024ec8da53760af91a33fb8f6a15ff'
SMILES = 'CCO'
OUT = 'chemberta_CCO_embedding.xlsx'

tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION)
model = AutoModel.from_pretrained(MODEL, revision=REVISION)
model.eval()
encoded = tokenizer(SMILES, return_tensors='pt')
with torch.no_grad():
    output = model(**encoded, output_hidden_states=True)

ids = encoded['input_ids'][0].tolist()
tokens = tokenizer.convert_ids_to_tokens(ids)
last = output.last_hidden_state[0]
special = set(tokenizer.all_special_ids)
keep = torch.tensor([i not in special for i in ids])
mean = last[keep].mean(dim=0)

wb = Workbook()
ws = wb.active
ws.title = 'MeanEmbedding'
ws.append(['SMILES', 'Model', 'Revision', 'Pooling', 'Embedding dimension'])
ws.append([SMILES, MODEL, REVISION, 'Last hidden state; mean excluding [CLS]/[SEP]', int(mean.shape[0])])
ws.append([])
ws.append(['dimension', 'value'])
for i, value in enumerate(mean.tolist()):
    ws.append([i, value])

wt = wb.create_sheet('TokenEmbeddings')
wt.append(['token_index', 'token', 'input_id'] + [f'dim_{i}' for i in range(last.shape[1])])
for i, (tok, input_id, vec) in enumerate(zip(tokens, ids, last.tolist())):
    wt.append([i, tok, input_id] + vec)

wm = wb.create_sheet('AllHiddenStates')
wm.append(['layer', 'token_index', 'token', 'input_id'] + [f'dim_{i}' for i in range(last.shape[1])])
for layer, hidden in enumerate(output.hidden_states):
    for i, (tok, input_id, vec) in enumerate(zip(tokens, ids, hidden[0].tolist())):
        wm.append([layer, i, tok, input_id] + vec)

for sheet in wb.worksheets:
    sheet.freeze_panes = 'A2'
    for cell in sheet[1]:
        cell.font = Font(name='Arial', bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='1F4E78')
        cell.alignment = Alignment(horizontal='center')
    for row in sheet.iter_rows():
        for cell in row:
            cell.font = Font(name='Arial', bold=cell.font.bold)
    for col in range(1, min(sheet.max_column, 8) + 1):
        sheet.column_dimensions[get_column_letter(col)].width = 18
    if sheet.max_column > 8:
        for col in range(9, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(col)].width = 12

wb.save(OUT)
print(OUT)
